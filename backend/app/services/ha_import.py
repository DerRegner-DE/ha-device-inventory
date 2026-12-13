"""Import HA devices into Geräteverwaltung inventory."""

from __future__ import annotations

import logging
import re
from uuid import uuid4
from typing import Any

from app.database import get_db, dicts_from_rows
from app.services.ha_client import get_ha_device_registry, get_ha_entity_registry, get_areas

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Map HA entity domains to device types
# ---------------------------------------------------------------------------
DOMAIN_TO_TYPE = {
    "light": "Leuchtmittel",
    "switch": "Aktor/Relais",
    "cover": "Rollladen",
    "climate": "Thermostat",
    "camera": "Kamera",
    "media_player": "Streaming",
    "sensor": "Sensor",
    "binary_sensor": "Sensor",
    "vacuum": "Mähroboter",
    "lawn_mower": "Mähroboter",
    "lock": "Schloss",
    "fan": "Ventilator",
    "alarm_control_panel": "Alarmanlage",
    "siren": "Alarmanlage",
    "valve": "Bewässerung",
    "water_heater": "Haushaltsgerät",
    "humidifier": "Haushaltsgerät",
    "remote": "Fernbedienung",
    "number": "Sensor",
    "select": "Sensor",
    "button": "Sonstiges",
    "update": "Sonstiges",
    "device_tracker": "Sonstiges",
    "weather": "Sensor",
    "image": "Kamera",
    "event": "Sensor",
    "text": "Sonstiges",
    "todo": "Sonstiges",
    "calendar": "Sonstiges",
    "scene": "Sonstiges",
    "automation": "Sonstiges",
    "script": "Sonstiges",
}

# ---------------------------------------------------------------------------
# Integration → device type (50+ entries)
# ---------------------------------------------------------------------------
INTEGRATION_TYPE_MAP = {
    # Netzwerk
    "fritz": "Router",
    "fritzbox": "Router",
    "unifi": "Router",
    "mikrotik": "Router",
    "netgear": "Router",
    "linksys": "Router",
    "synology_dsm": "Router",
    "speedtest": "Router",
    # Klingeln & Kameras
    "ring": "Türklingel",
    "blink": "Kamera",
    "nest": "Kamera",
    "amcrest": "Kamera",
    "reolink": "Kamera",
    "dahua": "Kamera",
    "onvif": "Kamera",
    "doorbird": "Türklingel",
    "eufy": "Kamera",
    "yi": "Kamera",
    # Sprachassistenten
    "alexa_media": "Sprachassistent",
    "alexa_devices": "Sprachassistent",
    # Licht
    "hue": "Leuchtmittel",
    "tradfri": "Leuchtmittel",
    "yeelight": "Leuchtmittel",
    "wled": "Leuchtmittel",
    "lifx": "Leuchtmittel",
    "nanoleaf": "Leuchtmittel",
    "govee": "Leuchtmittel",
    # Aktoren / Relais / Steckdosen
    "shelly": "Aktor/Relais",
    "tasmota": "Aktor/Relais",
    "tplink": "Steckdose",
    "tuya": "Steckdose",
    "localtuya": "Steckdose",
    "esphome": "Sensor",
    "switchbot": "Aktor/Relais",
    "wemo": "Steckdose",
    "kasa": "Steckdose",
    "meross": "Steckdose",
    # Thermostate & Heizung
    "boschshc": "Thermostat",
    "homematicip_cloud": "Thermostat",
    "tado": "Thermostat",
    "netatmo": "Thermostat",
    "ecobee": "Thermostat",
    "honeywell": "Thermostat",
    "evohome": "Thermostat",
    # Haushaltsgeräte
    "home_connect": "Haushaltsgerät",
    "roomba": "Mähroboter",
    "roborock": "Mähroboter",
    "ecovacs": "Mähroboter",
    "irobot": "Mähroboter",
    "landroid_cloud": "Mähroboter",
    "husqvarna_automower": "Mähroboter",
    # Medien & Streaming
    "dlna_dmr": "Streaming",
    "dlna_dms": "Streaming",
    "playstation_network": "Streaming",
    "xbox": "Streaming",
    "apple_tv": "Streaming",
    "androidtv": "Smart TV",
    "samsungtv": "Smart TV",
    "webostv": "Smart TV",
    "sony_bravia": "Smart TV",
    "philips_tv": "Smart TV",
    "vizio": "Smart TV",
    "plex": "Streaming",
    "kodi": "Streaming",
    "roku": "Streaming",
    "chromecast": "Streaming",
    # Lautsprecher
    "sonos": "Lautsprecher",
    "google_cast": "Lautsprecher",
    "snapcast": "Lautsprecher",
    "squeezebox": "Lautsprecher",
    "bluesound": "Lautsprecher",
    "denon": "Lautsprecher",
    "yamaha": "Lautsprecher",
    "bang_olufsen": "Lautsprecher",
    # Smartphone / Mobile
    "mobile_app": "Smartphone",
    # Drucker
    "ipp": "Drucker",
    # Displays / Dashboards
    "browser_mod": "Display",
    "fully_kiosk": "Display",
    # Gateways & Controller
    "zha": "Controller/Gateway",
    "deconz": "Controller/Gateway",
    "zigbee2mqtt": "Controller/Gateway",
    "zwave_js": "Controller/Gateway",
    "matter": "Controller/Gateway",
    "homekit_controller": "Controller/Gateway",
    # Fernbedienung
    "broadlink": "Fernbedienung",
    "harmony": "Fernbedienung",
    # Sicherheit
    "verisure": "Alarmanlage",
    "arlo": "Kamera",
    # Energie
    "shelly": "Aktor/Relais",
    "fronius": "Sensor",
    "solar_edge": "Sensor",
    "enphase_envoy": "Sensor",
    "tibber": "Sensor",
    # MQTT / generisch – type depends on entities
    "mqtt": None,
    # Sensoren / Wetter
    "openweathermap": "Sensor",
    "met": "Sensor",
    "co2signal": "Sensor",
    "airvisual": "Sensor",
    # v3.1.0: Geraete der Bluetooth-Integration sind die Adapter selbst
    # (Forum #47: "Bluetooth USB Adapter als Steckdose").
    "bluetooth": "Controller/Gateway",
    "bosch_shc": "Thermostat",
}

# v3.1.0 (Roadmap Nr. 8): Plattform-Integrationen bringen Geraete jeder Art
# mit — ein ZHA-Geraet kann Lampe, Taster oder Rauchmelder sein, ein Shelly
# auch ein Thermometer, ein Hue-Geraet auch ein Bewegungsmelder. Fuer sie ist
# der Eintrag oben nur noch Rueckfall, wenn die Entities nichts hergeben.
# Vorher gewann die Integration immer: jedes ZHA-/Z2M-Geraet wurde
# "Controller/Gateway", jede IKEA-Fernbedienung ueber tradfri "Leuchtmittel".
PLATFORM_INTEGRATIONS = {
    "zha", "deconz", "zigbee2mqtt", "zwave_js", "matter", "homekit_controller",
    "mqtt", "hue", "tradfri", "shelly", "tasmota", "esphome",
    "tuya", "localtuya", "tplink", "kasa", "wemo", "meross", "switchbot",
    "boschshc", "bosch_shc", "homematicip_cloud", "netatmo", "tado",
    "xiaomi_miio", "xiaomi_aqara", "smartthings", "fibaro", "lutron_caseta",
}

# ---------------------------------------------------------------------------
# Manufacturer + Model → device type (more specific)
# Uses (manufacturer_keyword, model_pattern) → type
# ---------------------------------------------------------------------------
MANUFACTURER_MODEL_HINTS: list[tuple[list[str], str | None, str]] = [
    # (manufacturer_keywords, model_regex_or_None, device_type)
    # Sprachassistenten
    (["amazon"], r"echo|alexa", "Sprachassistent"),
    (["amazon"], r"fire.*tv|firetv|fire.*stick", "Streaming"),
    (["amazon"], r"fire.*tablet|kindle", "Tablet"),
    (["amazon"], None, "Sprachassistent"),  # default Amazon
    (["google"], r"home|nest.*hub|nest.*mini|nest.*audio", "Sprachassistent"),
    (["google"], r"chromecast|chrome.*cast", "Streaming"),
    (["google"], r"pixel", "Smartphone"),
    (["google"], None, "Sprachassistent"),  # default Google
    # Apple
    (["apple"], r"apple.*tv|appletv", "Streaming"),
    (["apple"], r"homepod", "Lautsprecher"),
    (["apple"], r"ipad", "Tablet"),
    (["apple"], r"iphone", "Smartphone"),
    (["apple"], r"mac|imac|macbook", "Sonstiges"),
    (["apple"], None, "Streaming"),  # default Apple
    # Samsung – TV vs Smartphone vs appliance. NO default: Samsung makes
    # fridges, ovens, washers, printers, monitors — defaulting to "Smartphone"
    # miscategorises those.
    (["samsung"], r"tv|ue\d|qe\d|qn\d|un\d|frame|serif|sero|neo|crystal|qled|oled", "Smart TV"),
    (["samsung"], r"galaxy|sm-", "Smartphone"),
    (["samsung"], r"tab", "Tablet"),
    (["samsung"], r"wasch|trockn|kühl|gefrier|oven|herd|spül|geschirr", "Haushaltsgerät"),
    # Xiaomi – NO default: Xiaomi covers sensors, vacuums, lights, cameras,
    # air purifiers, kettles, toothbrushes, etc. Previous default "Smartphone"
    # mis-classified everything that didn't match a specific pattern.
    (["xiaomi"], r"tv|mi.*box|stick", "Smart TV"),
    (["xiaomi"], r"vacuum|roborock|dreame", "Mähroboter"),
    (["xiaomi"], r"gateway|hub", "Controller/Gateway"),
    (["xiaomi"], r"lamp|bulb|yeelight|ceiling", "Leuchtmittel"),
    (["xiaomi"], r"plug|socket|power.*strip", "Steckdose"),
    (["xiaomi"], r"sensor|thermo|hygro|door|window|motion|button", "Sensor"),
    (["xiaomi"], r"tab|pad", "Tablet"),
    (["xiaomi"], r"phone|redmi|mi\s?\d", "Smartphone"),
    # Sonos
    (["sonos"], None, "Lautsprecher"),
    # Netzwerk
    (["avm", "fritz"], None, "Router"),
    (["ubiquiti", "unifi"], None, "Router"),
    (["netgear"], None, "Router"),
    (["tp-link", "tplink"], r"deco|archer|router", "Router"),
    (["tp-link", "tplink"], r"tapo.*cam|kasa.*cam", "Kamera"),
    # v3.1.0 (Roadmap Nr. 8): UB400/UB500 sind Bluetooth-USB-Adapter, keine
    # Steckdosen.
    (["tp-link", "tplink"], r"\bub\d{3}\b|bluetooth|usb", "Controller/Gateway"),
    (["tp-link", "tplink"], None, "Steckdose"),
    # Kameras
    (["ring"], None, "Türklingel"),
    (["blink"], None, "Kamera"),
    (["reolink"], None, "Kamera"),
    (["eufy"], r"cam", "Kamera"),
    (["eufy"], r"lock", "Schloss"),
    (["eufy"], None, "Kamera"),
    # Shelly – Aktoren
    (["shelly"], None, "Aktor/Relais"),
    # Drucker
    (["hp", "hewlett"], r"laser|mfp|officejet|deskjet|envy|pagewide", "Drucker"),
    (["canon"], r"pixma|selphy|imageclass", "Drucker"),
    (["epson"], r"et-|xp-|wf-|ecotank|workforce", "Drucker"),
    (["brother"], r"mfc|dcp|hl-", "Drucker"),
    (["hp", "canon", "epson", "brother"], None, "Drucker"),
    # Garten
    (["worx", "landroid"], None, "Mähroboter"),
    (["gardena"], None, "Bewässerung"),
    (["husqvarna"], None, "Mähroboter"),
    # Haushaltsgeräte
    (["siemens"], r"sn\d|wm\d|wt\d|iq\d|oven|herd|kühl|küchen|spül|geschirr|wasch|trockn", "Haushaltsgerät"),
    (["bosch"], r"sms|wan|wgg|hbs|serie|oven|herd|kühl|küchen|spül|geschirr|wasch|trockn", "Haushaltsgerät"),
    (["miele"], None, "Haushaltsgerät"),
    (["lg"], r"tv|oled|nano|55|65|75|43|webos", "Smart TV"),
    (["lg"], r"wasch|trockn|kühl|dishwash", "Haushaltsgerät"),
    (["lg"], None, "Smart TV"),
    # Tuya / generic: NO default category. Tuya covers plugs, sensors,
    # fingerbots, rain sensors, switches, lights, curtains, etc. — a default of
    # "Steckdose" historically mis-categorised >50% of Tuya devices. Let the
    # entity-domain / device_class logic classify these instead.
    # Thermostate
    (["bosch"], r"shc|smart.*home|therm|room.*climate", "Thermostat"),
    (["homematic", "eq-3", "eqiva"], None, "Thermostat"),
    (["tado"], None, "Thermostat"),
    (["netatmo"], r"therm|valve", "Thermostat"),
    (["netatmo"], None, "Sensor"),
    # Ikea — v3.1.0 (Roadmap Nr. 8, Forum #47): kein Pauschal-"Leuchtmittel"
    # mehr. ON/OFF-Switch, RODRET, STYRBAR usw. landeten sonst als Leuchten.
    # Lampen erkennt die light-Domain ohnehin vorher.
    (["ikea"], r"remote|switch|rodret|styrbar|somrig|shortcut|dimmer|on/off|button|knapp", "Schalter/Taster"),
    (["ikea"], r"outlet|plug|tretakt|askvader", "Steckdose"),
    (["ikea"], r"motion|sensor|parasoll|vallhorn|badring|vindstyrka|timmerflotte|myggspray|myggbett", "Sensor"),
    (["ikea"], r"starkvind|fornuftig|förnuftig|air purifier", "Ventilator"),
    (["ikea"], r"repeater|signal", "Repeater"),
    (["ikea"], r"gateway|dirigera|hub", "Controller/Gateway"),
    (["ikea"], r"bulb|lamp|led|driver|panel|tradfri", "Leuchtmittel"),
    # Sony
    (["sony"], r"tv|bravia|xr-|kd-", "Smart TV"),
    (["sony"], r"playstation|ps\d", "Streaming"),
    (["sony"], None, "Smart TV"),
    # Denon / Yamaha
    (["denon", "marantz"], None, "Lautsprecher"),
    (["yamaha"], r"receiver|av|rx-", "Lautsprecher"),
]

# Simple manufacturer fallback (no model check needed)
MANUFACTURER_SIMPLE_HINTS = {
    ("worx", "landroid"): "Mähroboter",
}

# ---------------------------------------------------------------------------
# Network type mapping
# ---------------------------------------------------------------------------
NETWORK_MAP = {
    "zha": "Zigbee",
    "zigbee2mqtt": "Zigbee",
    "deconz": "Zigbee",
    "hue": "Zigbee",
    "tradfri": "Zigbee",
    "zwave_js": "Z-Wave",
    "zwave": "Z-Wave",
    "mqtt": "WLAN",
    "tasmota": "WLAN",
    "esphome": "WLAN",
    "shelly": "WLAN",
    "tplink": "WLAN",
    "kasa": "WLAN",
    "tuya": "WLAN",
    "localtuya": "WLAN",
    "wled": "WLAN",
    "yeelight": "WLAN",
    "meross": "WLAN",
    "switchbot": "Bluetooth",
    "fritz": "LAN",
    "fritzbox": "LAN",
    "unifi": "LAN",
    "synology_dsm": "LAN",
    "mobile_app": "WLAN",
    "bluetooth": "Bluetooth",
    "ble": "Bluetooth",
    "homematicip_cloud": "HomeMatic RF",
    "matter": "Thread/Matter",
    "homekit_controller": "WLAN",
    "homekit": "WLAN",
    "broadlink": "WLAN",
    "sonos": "WLAN",
    "google_cast": "WLAN",
    "apple_tv": "WLAN",
    "samsungtv": "LAN",
    "webostv": "LAN",
    "dlna_dmr": "LAN",
    "ipp": "LAN",
    "ring": "WLAN",
    "blink": "WLAN",
    "nest": "WLAN",
    "ecobee": "WLAN",
    "tado": "WLAN",
}

# ---------------------------------------------------------------------------
# Integrations that passively observe a device on the network (device
# trackers, presence detection, MAC-level routers) instead of actually
# controlling it. A Shelly plug on WiFi often has both a ``shelly`` config
# entry (controls it) and a ``fritz`` config entry (FritzBox sees it as a
# LAN client) — the controlling integration should win when we derive the
# network type, otherwise every WiFi-Shelly ends up as "LAN".
# ---------------------------------------------------------------------------
TRACKER_INTEGRATIONS = {
    "fritz", "fritzbox",
    "unifi", "unifi_direct",
    "asuswrt",
    "mikrotik", "keenetic_ndms2", "tplink_omada",
    "nmap_tracker", "ping",
    "dhcp", "snmp",
    "device_tracker",
    "bluetooth_le_tracker", "bluetooth_tracker",
    "ibeacon", "private_ble_device",
    "huawei_lte",
    "mqtt_room",
}

# v3.1.0: Integrationen, deren via_device nur die Netzwerk-Topologie
# beschreibt (wer haengt an welchem Router), nicht "ist Teil von".
TOPOLOGY_INTEGRATIONS = TRACKER_INTEGRATIONS | {"upnp", "dlna_dms", "ssdp"}


def _resolve_primary_integration(
    device: dict, config_entry_domains: dict[str, str]
) -> str | None:
    """Pick the primary controlling integration for a device.

    HA 2024.10+ sets ``primary_config_entry`` on the device record — that is
    authoritative. On older versions fall back to scanning ``config_entries``
    but prefer non-tracker integrations, so a Shelly plug with both
    ``shelly`` and ``fritz`` config entries is reported as Shelly (WLAN),
    not as FritzBox (LAN).
    """
    primary = device.get("primary_config_entry")
    if primary and primary in config_entry_domains:
        return config_entry_domains[primary]

    non_tracker: str | None = None
    tracker: str | None = None
    for ce_id in device.get("config_entries", []):
        domain = config_entry_domains.get(ce_id)
        if not domain:
            continue
        if domain in TRACKER_INTEGRATIONS:
            if tracker is None:
                tracker = domain
        else:
            non_tracker = domain
            break

    return non_tracker or tracker


# ---------------------------------------------------------------------------
# Entry types to skip (not physical devices)
# ---------------------------------------------------------------------------
SKIP_ENTRY_TYPES = {"service"}


# ---------------------------------------------------------------------------
# device_class → category mapping. HA device_class is the most authoritative
# signal available (set by the integration itself, not guessed). Tuples of
# (domain, device_class) map to categories. Use None for "any domain".
# ---------------------------------------------------------------------------
DEVICE_CLASS_TO_TYPE: dict[tuple[str | None, str], str] = {
    # media_player device_classes
    ("media_player", "tv"): "Smart TV",
    ("media_player", "speaker"): "Lautsprecher",
    ("media_player", "receiver"): "Lautsprecher",
    # switch device_classes
    ("switch", "outlet"): "Steckdose",
    ("switch", "switch"): "Aktor/Relais",
    # cover device_classes (window covers → Rollladen; garage/gate/door → Sonstiges for now)
    ("cover", "awning"): "Rollladen",
    ("cover", "blind"): "Rollladen",
    ("cover", "curtain"): "Rollladen",
    ("cover", "shade"): "Rollladen",
    ("cover", "shutter"): "Rollladen",
    ("cover", "window"): "Rollladen",
    # v3.1.0: Taster/Fernbedienungen melden Tastendruecke als event-Entity.
    ("event", "button"): "Schalter/Taster",
    ("event", "doorbell"): "Türklingel",
    # Any-domain: these are almost always sensor-like
    (None, "smoke"): "Sensor",
    (None, "gas"): "Sensor",
    (None, "co"): "Sensor",
    (None, "co2"): "Sensor",
    (None, "carbon_dioxide"): "Sensor",
    (None, "carbon_monoxide"): "Sensor",
    (None, "door"): "Sensor",
    (None, "window"): "Sensor",
    (None, "opening"): "Sensor",
    (None, "motion"): "Sensor",
    (None, "moisture"): "Sensor",
    (None, "occupancy"): "Sensor",
    (None, "presence"): "Sensor",
    (None, "temperature"): "Sensor",
    (None, "humidity"): "Sensor",
    (None, "illuminance"): "Sensor",
    (None, "pressure"): "Sensor",
    (None, "battery"): "Sensor",
    (None, "vibration"): "Sensor",
    (None, "sound"): "Sensor",
    (None, "tamper"): "Sensor",
    (None, "safety"): "Sensor",
    (None, "heat"): "Sensor",
    (None, "cold"): "Sensor",
    (None, "power"): "Sensor",
    (None, "energy"): "Sensor",
    (None, "voltage"): "Sensor",
    (None, "current"): "Sensor",
}

# v3.1.0 (Roadmap Nr. 8): Messwerte, die fast jedes Geraet nebenbei liefert —
# eine Lampe mit Leistungsmessung, ein Taster mit Batterie, ein Herd mit
# Temperatur. Sie duerfen Domain und Hersteller nicht mehr ueberstimmen und
# zaehlen erst ganz am Ende als Hinweis auf "Sensor".
_WEAK_DEVICE_CLASSES = {
    "battery", "power", "energy", "voltage", "current",
    "temperature", "humidity", "illuminance", "pressure",
}

_APPLIANCE_NAME = (
    r"herd|backofen|ofen|kochfeld|induktion|dunstabzug|geschirrsp[uü]ler|"
    r"sp[uü]lmaschine|waschmaschine|w[aä]schetrockner|trockner|k[uü]hlschrank|"
    r"gefrier\w*|mikrowelle|kaffeevollautomat|oven|stove|cooktop|hob|dishwasher|"
    r"washer|dryer|fridge|freezer|microwave"
)
_OUTLET_NAME = r"steckdose|zwischenstecker|plug|socket|outlet|steckerleiste"


def _entity_classes_and_domains(entities: list[dict]) -> tuple[set[tuple[str, str]], set[str]]:
    """Extract (domain, device_class) tuples and domain set from entity list.

    Uses ``device_class`` (user override) or ``original_device_class`` (set by
    integration) — both are part of the entity registry and don't require
    state fetches.
    """
    dc_pairs: set[tuple[str, str]] = set()
    domains: set[str] = set()
    for ent in entities:
        entity_id = ent.get("entity_id") or ""
        if not entity_id or "." not in entity_id:
            continue
        domain = entity_id.split(".", 1)[0]
        domains.add(domain)
        dc = ent.get("device_class") or ent.get("original_device_class")
        if dc:
            dc_pairs.add((domain, dc.lower()))
    return dc_pairs, domains


def _guess_device_type_with_evidence(
    device: dict, entities: list[dict],
    integration_domain: str | None = None,
) -> tuple[str, str]:
    """Guess the device type and return the reasoning as a short string.

    Classifier priority (unchanged from v2.4.0):
    1. Entity ``device_class`` (set by integration)
    2. Entity domain (unambiguous HA typing)
    3. Manufacturer + model/name patterns with word boundaries
    4. Name patterns as last resort with word boundaries
    5. Remaining-domain fallbacks (switch, sensor-only)

    Returns ``(type, evidence)`` where ``evidence`` is a machine-ish short
    string meant for the preview UI, e.g.
    ``"device_class=smoke on binary_sensor"`` or ``"name match: fernseher"``.
    """
    manufacturer = (device.get("manufacturer") or "").lower()
    model = (device.get("model") or "").lower()
    name = (device.get("name_by_user") or device.get("name") or "").lower()

    dc_pairs, domains = _entity_classes_and_domains(entities)

    # --- 1. device_class is king ---------------------------------------------
    # Sortiert, damit das Ergebnis nicht von der Mengen-Reihenfolge abhaengt;
    # reine Messwerte (battery, power, ...) zaehlen hier nicht.
    for domain, dc in sorted(dc_pairs):
        if dc in _WEAK_DEVICE_CLASSES:
            continue
        # Box-Test 04.10.2026: Bosch-Heizkoerperthermostate haben einen
        # Kindersicherungs-Schalter mit device_class "switch" -- der darf die
        # climate-Domain nicht ueberstimmen. Schalter entscheidet Schritt 4.
        if (domain, dc) == ("switch", "switch"):
            continue
        if (domain, dc) in DEVICE_CLASS_TO_TYPE:
            return DEVICE_CLASS_TO_TYPE[(domain, dc)], f"device_class={dc} on {domain}"
        if (None, dc) in DEVICE_CLASS_TO_TYPE:
            return DEVICE_CLASS_TO_TYPE[(None, dc)], f"device_class={dc}"

    # --- 2. Entity domain (unambiguous HA typing) ----------------------------
    priority_domains = [
        ("lawn_mower", "Mähroboter"),
        ("vacuum", "Mähroboter"),
        ("lock", "Schloss"),
        ("camera", "Kamera"),
        ("alarm_control_panel", "Alarmanlage"),
        ("siren", "Alarmanlage"),
        ("cover", "Rollladen"),
        ("climate", "Thermostat"),
        ("fan", "Ventilator"),
        ("humidifier", "Haushaltsgerät"),
        ("water_heater", "Haushaltsgerät"),
        ("valve", "Bewässerung"),
        ("remote", "Fernbedienung"),
        ("light", "Leuchtmittel"),
    ]
    for domain_name, category in priority_domains:
        if domain_name in domains:
            return category, f"domain={domain_name}"

    # media_player without device_class — use manufacturer then word-boundary name match.
    if "media_player" in domains:
        name_and_model = f"{model} {name}"
        if any(kw in manufacturer for kw in ("amazon",)) or \
                re.search(r"\b(echo|alexa)\b", name_and_model, re.IGNORECASE):
            return "Sprachassistent", "media_player + manufacturer/name: amazon/echo/alexa"
        if any(kw in manufacturer for kw in ("google",)) and \
                re.search(r"\b(nest.*hub|home.*mini|nest.*audio|nest.*mini)\b", name_and_model, re.IGNORECASE):
            return "Sprachassistent", "media_player + google + nest/home match"
        if any(kw in manufacturer for kw in ("sonos", "denon", "yamaha", "bang", "bose", "marantz")):
            return "Lautsprecher", f"media_player + manufacturer={manufacturer}"
        if any(kw in manufacturer for kw in ("samsung", "lg", "sony", "philips", "vizio", "tcl", "hisense", "panasonic")):
            return "Smart TV", f"media_player + TV-manufacturer={manufacturer}"
        if re.search(r"\b(tv|television|fernseher|smart[- ]?tv)\b", name_and_model, re.IGNORECASE):
            return "Smart TV", "media_player + name match: tv/fernseher"
        if re.search(r"\b(speaker|lautsprecher|soundbar|homepod|home[- ]?pod)\b", name_and_model, re.IGNORECASE):
            return "Lautsprecher", "media_player + name match: speaker/lautsprecher/homepod"
        return "Streaming", "media_player fallback"

    # --- 3. Manufacturer + model patterns ------------------------------------
    for mfr_keywords, model_pattern, dtype in MANUFACTURER_MODEL_HINTS:
        if any(kw in manufacturer for kw in mfr_keywords):
            matched_mfr = next(kw for kw in mfr_keywords if kw in manufacturer)
            if model_pattern is None:
                return dtype, f"manufacturer={matched_mfr} (no model pattern)"
            if re.search(model_pattern, model, re.IGNORECASE):
                return dtype, f"manufacturer={matched_mfr} + model pattern"
            if re.search(rf"\b(?:{model_pattern})\b", name, re.IGNORECASE):
                return dtype, f"manufacturer={matched_mfr} + name pattern (word-boundary)"

    # --- 4. Name/model patterns — LAST resort, word boundaries only ----------
    name_and_model = f"{model} {name}"
    # v3.1.0 (Roadmap Nr. 8, Forum #47): Ein Zwischenstecker heisst nach dem,
    # was an ihm haengt — "Steckdose Fernseher" ist keine Smart TV,
    # "Waschmaschine" am Shelly Plug keine Waschmaschine. Hat das Geraet eine
    # switch-Entity, beschreibt der Name die Last, nicht das Geraet.
    if "switch" in domains:
        if re.search(rf"\b({_OUTLET_NAME})\b", name_and_model, re.IGNORECASE) or \
                re.search(r"\b(tv|television|fernseher|smart[- ]?tv)\b|" + rf"\b({_APPLIANCE_NAME})\b",
                          name_and_model, re.IGNORECASE):
            return "Steckdose", "domain=switch + name of the connected load/plug"
        return "Aktor/Relais", "domain=switch (no device_class — could be relay or outlet)"
    # Box-Test 04.10.2026: Tuya-Zwischenstecker, die nur Messwerte melden
    # ("Tuya smart plug"), wurden zu "Sensor". Nennt sich das MODELL selbst
    # Stecker, ist es einer -- der Name kann dagegen die Last sein.
    if re.search(rf"\b({_OUTLET_NAME})\b", model, re.IGNORECASE):
        return "Steckdose", "model name: plug/socket"
    if re.search(r"\b(rollladen|rolladen|rollo|jalousie|raffstore|markise|blind|shutter|curtain)\b",
                 name_and_model, re.IGNORECASE):
        return "Rollladen", "name match: rollladen/rollo/jalousie"
    # Box-Test 04.10.2026: der Bosch-Wasseralarm meldet in HA nur einen
    # Stummschalt-Button; ohne diese Regel fiel er auf "Thermostat" zurueck.
    if re.search(r"(wasser(alarm|melder|sensor)|water[ _-]?(alarm|leak|sensor)|leck|leak|flood|"
                 r"rauch(melder|warn)|smoke|kohlenmonoxid)", name_and_model, re.IGNORECASE):
        return "Sensor", "name/model match: wasser/rauch/leck"
    if re.search(rf"\b({_APPLIANCE_NAME})\b", name_and_model, re.IGNORECASE):
        return "Haushaltsgerät", "name match: appliance (herd/ofen/waschmaschine/...)"
    if re.search(r"\b(bridge|gateway|coordinator|koordinator|hub)\b", name_and_model, re.IGNORECASE):
        return "Controller/Gateway", "name match: bridge/gateway/hub"
    if re.search(r"\b(tv|television|fernseher|smart[- ]?tv)\b", name_and_model, re.IGNORECASE):
        return "Smart TV", "name match: tv/fernseher (no device_class/domain hint)"
    if re.search(r"\b(echo|alexa)\b", name_and_model, re.IGNORECASE):
        return "Sprachassistent", "name match: echo/alexa"
    if re.search(r"\b(fire[- ]?tv|fire[- ]?stick)\b", name_and_model, re.IGNORECASE):
        return "Streaming", "name match: fire tv/stick"
    if re.search(r"\brepeater\b", name_and_model, re.IGNORECASE):
        return "Repeater", "name match: repeater"
    if re.search(r"\b(homepod|home[- ]?pod)\b", name_and_model, re.IGNORECASE):
        return "Lautsprecher", "name match: homepod"
    if re.search(r"\b(ipad|tablet)\b", name_and_model, re.IGNORECASE):
        return "Tablet", "name match: ipad/tablet"
    if re.search(r"\b(display|dashboard|wandpanel)\b", name_and_model, re.IGNORECASE):
        return "Display", "name match: display/dashboard/wandpanel"

    # --- 5. Fallbacks on remaining domains -----------------------------------
    # (switch wird seit v3.1.0 in Schritt 4 entschieden.)
    sensor_only = {"sensor", "binary_sensor", "update", "button", "number",
                   "select", "device_tracker", "event", "text"}
    if domains and domains <= sensor_only:
        if "event" in domains:
            return "Schalter/Taster", "only event/sensor domains (button presses)"
        if "sensor" in domains or "binary_sensor" in domains:
            return "Sensor", "only sensor/binary_sensor domains"

    weak = sorted(dc for _dom, dc in dc_pairs if dc in _WEAK_DEVICE_CLASSES)
    if weak:
        return "Sensor", f"device_class={weak[0]} (measurement only)"

    return "Sonstiges", "no matching signal — default"


def classify_device(device: dict, entities: list[dict],
                    integration_domain: str | None) -> tuple[str, str]:
    """Import and "Kategorien neu zuordnen" share this entry point.

    v3.1.0 (Roadmap Nr. 8): Integrationen, die genau eine Geraeteart liefern
    (fritz, ring, sonos, home_connect, bluetooth ...), entscheiden weiter
    sofort. Bei Plattform-Integrationen entscheiden die Entities; die
    Integration greift nur, wenn sonst "Sonstiges" herauskaeme.
    """
    int_type, int_evidence = _guess_type_from_integration_with_evidence(integration_domain)
    if int_type is not None and integration_domain not in PLATFORM_INTEGRATIONS:
        return int_type, int_evidence or f"integration={integration_domain}"
    dtype, evidence = _guess_device_type_with_evidence(device, entities, integration_domain)
    if dtype == "Sonstiges" and int_type is not None:
        return int_type, f"integration={integration_domain} (fallback)"
    return dtype, evidence


def _guess_device_type(device: dict, entities: list[dict],
                       integration_domain: str | None = None) -> str:
    """Thin wrapper that returns only the type, for existing callers.

    New preview/apply endpoints use ``_guess_device_type_with_evidence``
    directly to also get the reasoning string.
    """
    return _guess_device_type_with_evidence(device, entities, integration_domain)[0]


def _identifier_values(device: dict) -> list[str]:
    """All second elements of a device's ``identifiers``, lowercased."""
    out: list[str] = []
    for ident in device.get("identifiers") or []:
        if isinstance(ident, (list, tuple)) and len(ident) >= 2:
            second = ident[1]
        elif isinstance(ident, str):
            second = ident
        else:
            continue
        if isinstance(second, str):
            out.append(second.lower())
    return out


def build_mqtt_bridge_networks(devices: list[dict]) -> dict[str, str]:
    """Map bridge ``device_id`` → network for MQTT gateways.

    Zigbee2MQTT and the Z-Wave-JS-UI bridge both publish their devices
    through the ``mqtt`` integration. The child devices point at the bridge
    via ``via_device_id``, which makes the bridge the most reliable evidence
    for the real radio — much better than looking for the word "zigbee" in a
    device name (a Z2M lamp is called after its manufacturer, e.g. "BSEED").
    """
    bridges: dict[str, str] = {}
    for dev in devices:
        did = dev.get("id")
        if not did:
            continue
        haystack = " ".join(
            [
                (dev.get("manufacturer") or ""),
                (dev.get("name_by_user") or dev.get("name") or ""),
                (dev.get("model") or ""),
            ]
            + _identifier_values(dev)
        ).lower()
        if "zigbee2mqtt" in haystack:
            bridges[did] = "Zigbee"
        elif "zwavejs2mqtt" in haystack or "zwave_js_ui" in haystack or "zwave-js-ui" in haystack:
            bridges[did] = "Z-Wave"
    return bridges


def _guess_network(integration_domain: str | None,
                    device: dict | None = None,
                    bridge_networks: dict[str, str] | None = None) -> str | None:
    """Guess network type from integration and device info."""
    if not integration_domain:
        return None

    # MQTT devices might actually be Zigbee (via zigbee2mqtt) or Z-Wave.
    # Order matters: the two structural signals come first, the name-based
    # guess stays as a last resort. Without them every Z2M device fell through
    # to ``NETWORK_MAP["mqtt"] == "WLAN"``, because Z2M names its devices after
    # the manufacturer ("BSEED", "Tuya") — only the bridge itself carries the
    # word "Zigbee". Reported as GitHub #24.
    if integration_domain == "mqtt" and device:
        # 1. Identifier prefix — Z2M writes ``zigbee2mqtt_0xa4c138f38e048aa8``.
        for value in _identifier_values(device):
            if value.startswith("zigbee2mqtt"):
                return "Zigbee"
            if value.startswith(("zwavejs2mqtt", "zwave_js_ui", "zwavejs")):
                return "Z-Wave"

        # 2. The gateway the device hangs on.
        via = device.get("via_device_id")
        if via and bridge_networks and via in bridge_networks:
            return bridge_networks[via]

        # 3. Last resort: the words in model/name/manufacturer.
        model = (device.get("model") or "").lower()
        name = (device.get("name_by_user") or device.get("name") or "").lower()
        manufacturer = (device.get("manufacturer") or "").lower()
        combined = f"{model} {name} {manufacturer}"
        if "zigbee" in combined:
            return "Zigbee"
        if "zwave" in combined or "z-wave" in combined:
            return "Z-Wave"
        if "bluetooth" in combined or "ble" in combined:
            return "Bluetooth"

    return NETWORK_MAP.get(integration_domain)


# v3.1.0 (Roadmap Nr. 17): Stromversorgung beim Import. HA kennt sie nicht als
# Geraeteeigenschaft, aber jede Integration mit Batterie legt eine Entity mit
# device_class "battery" an. Nur belegte Faelle werden gesetzt — ohne Beleg
# bleibt das Feld leer, statt "230V" zu raten.
_RECHARGEABLE_DOMAINS = {"lawn_mower", "vacuum"}
_RECHARGEABLE_INTEGRATIONS = {"mobile_app"}


def _guess_power_source(device_entities: list[dict],
                        integration_domain: str | None) -> str | None:
    """Return "Batterie", "Akku" or None (no evidence)."""
    classes, domains = _entity_classes_and_domains(device_entities)
    device_classes = {dc for _dom, dc in classes}
    has_battery = bool(device_classes & {"battery", "battery_charging"})
    if not has_battery:
        return None
    if ("battery_charging" in device_classes
            or domains & _RECHARGEABLE_DOMAINS
            or integration_domain in _RECHARGEABLE_INTEGRATIONS):
        return "Akku"
    return "Batterie"


# v3.2.0 (Roadmap Nr. 26, Entscheidung Matthias 17.11.2026): "fest verbaut"
# wird aus dem Geraetetyp vorbelegt -- nur mit "yes" und nur in leere Felder.
# Ein "no" leitet niemand ab: dass ein Sensor NICHT fest verbaut ist, weiss
# nur der Nutzer.
FEST_VERBAUT_TYPES = frozenset({"Steckdose", "Lichtschalter", "Aktor/Relais", "Rollladen"})
_BATTERY_POWER = frozenset({"batterie", "akku"})

# Box-Test 13.12.2026 (3.2.0-preview.1, echte Anlage): 9 von 16 Vorbelegungen
# waren falsch. Typ "Steckdose" ist in der Praxis meist ein Zwischenstecker
# (Bosch PLUG_COMPACT, TP-Link P110, Tuya "Smart Plug"), und als
# "Aktor/Relais" landen auch Eintraege ganz ohne Hardware (Zigbee2MQTT
# Bridge, ein Dienst der Bosch-Zentrale, ein Server-Add-on). Beides bleibt
# leer -- lieber keine Vorbelegung als eine falsche.
_PLUG_IN_RE = re.compile(
    r"plug|stecker|steckdosenleiste|mehrfachsteckdose|power\s?strip"
    r"|control outlet|tretakt|inspelning|eve energy"
    r"|fritz!?\s?dect\s?2\d\d"
    r"|\b(?:kp|hs|p)1[0-2]\d\b",
    re.IGNORECASE,
)
_NO_HARDWARE_RE = re.compile(
    r"bridge|server|service|simulation|add-?on|in-process", re.IGNORECASE,
)


def guess_fest_verbaut(device_type: str | None, power: str | None,
                       name: str | None = None, model: str | None = None) -> str | None:
    """"yes" fuer Typen, die in der Wand bzw. Dose sitzen, sonst None.

    Batterie-/Akkugeraete bleiben unbekannt: ein Funktaster mit Knopfzelle ist
    als "Lichtschalter" kategorisiert, haengt aber nur an einem Klebepad.
    Ebenso bleibt leer, was nach Name oder Modell ein Zwischenstecker ist
    oder gar keine Hardware hat (siehe ``_PLUG_IN_RE``/``_NO_HARDWARE_RE``).
    """
    if not device_type or device_type not in FEST_VERBAUT_TYPES:
        return None
    if (power or "").strip().lower() in _BATTERY_POWER:
        return None
    text = f"{name or ''} {model or ''}"
    if _PLUG_IN_RE.search(text) or _NO_HARDWARE_RE.search(text):
        return None
    return "yes"


_MAC_RE = re.compile(r"^[0-9a-f]{2}([:-]?[0-9a-f]{2}){5}$", re.IGNORECASE)


def _device_identity(device: dict) -> tuple[str | None, str | None]:
    """(Seriennummer, MAC) aus der HA-Device-Registry.

    v3.1.0 (GitHub #25): HA kennt beides -- ``serial_number`` und
    ``connections`` mit ``("mac", ...)`` --, der Import liess es liegen.
    Die MAC wird einheitlich als ``AA:BB:CC:DD:EE:FF`` geschrieben.
    """
    serial = device.get("serial_number")
    serial = str(serial).strip() if serial else None
    mac = None
    for conn in device.get("connections") or []:
        if isinstance(conn, (list, tuple)) and len(conn) >= 2 and str(conn[0]).lower() == "mac":
            raw = str(conn[1]).strip()
            if _MAC_RE.match(raw):
                hexed = re.sub(r"[^0-9a-fA-F]", "", raw).upper()
                mac = ":".join(hexed[i:i + 2] for i in range(0, 12, 2))
                break
    return serial or None, mac


def _guess_type_from_integration(integration_domain: str | None) -> str | None:
    """Try to get device type from integration domain."""
    if not integration_domain:
        return None
    return INTEGRATION_TYPE_MAP.get(integration_domain)


def _guess_type_from_integration_with_evidence(
    integration_domain: str | None,
) -> tuple[str | None, str | None]:
    """Integration-based lookup with the matched integration returned as evidence."""
    if not integration_domain:
        return None, None
    hit = INTEGRATION_TYPE_MAP.get(integration_domain)
    if hit is None:
        return None, None
    return hit, f"integration={integration_domain}"


def _is_non_physical_device(device: dict, entities: list[dict],
                             integration_domain: str | None) -> bool:
    """Check if the device is non-physical (automation, service, helper, add-on, etc.)
    and should be skipped during import."""
    # Skip devices that the Geräteverwaltung add-on itself published via MQTT
    # Discovery. Each inventory item publishes to HA with identifiers of the
    # form ``[["mqtt", "geraeteverwaltung_<uuid>"]]`` (and a hub device
    # ``geraeteverwaltung_hub``). Without this filter, every re-import pulls
    # those virtual devices back into the inventory and doubles the count.
    identifiers = device.get("identifiers") or []
    for ident in identifiers:
        if isinstance(ident, (list, tuple)) and len(ident) >= 2:
            second = ident[1]
        elif isinstance(ident, str):
            second = ident
        else:
            continue
        if isinstance(second, str) and second.startswith("geraeteverwaltung"):
            return True

    # HA marks service-type entries with entry_type
    entry_type = device.get("entry_type")
    if entry_type in SKIP_ENTRY_TYPES:
        return True

    # Skip devices from integrations that don't represent physical hardware
    skip_integrations = {
        # HA internal / add-ons
        "hassio", "homeassistant", "hacs",
        # Weather / forecast
        "sun", "met", "openweathermap", "co2signal", "airvisual",
        "nws", "forecast_solar",
        # Virtual / helpers
        "google_translate", "shopping_list", "tod", "worldclock", "moon",
        "min_max", "bayesian", "trend", "derivative", "integration",
        "statistics", "utility_meter", "input_boolean", "input_number",
        "input_text", "input_select", "input_datetime", "input_button",
        "counter", "timer", "schedule", "template", "group",
        "person", "zone", "tag", "generic_thermostat",
        "threshold", "filter", "random", "switch_as_x",
        "uptime", "time_date", "workday", "season",
        # Voice pipeline (software, not hardware)
        "wyoming", "whisper", "piper", "openwakeword",
        # Virtual sensor integrations (no physical devices)
        "thermal_comfort", "ping", "dnsip", "systemmonitor",
        "cpu_speed", "command_line", "rest", "scrape",
        "snmp", "sql", "file", "folder", "history_stats",
        "generic", "local_ip", "version", "release",
        "compensation", "average",
        # Other software-only
        "bluetooth_adapters", "usb", "hardware",
        "energy", "backup", "analytics",
    }
    if integration_domain and integration_domain in skip_integrations:
        return True

    # Skip HA add-ons and software components by manufacturer
    manufacturer = (device.get("manufacturer") or "").lower()
    model = (device.get("model") or "").lower()

    skip_manufacturers = [
        "home assistant",
        "home assistant community",
        "nabu casa",
        "esphome dashboard",
        "thermal comfort",
        "ping",
    ]
    if any(m in manufacturer for m in skip_manufacturers):
        return True

    # Skip if model indicates software, not hardware
    skip_models = [
        "home assistant app",
        "home assistant add-on",
        "home assistant operating system",
        "home assistant supervisor",
        "home assistant core",
    ]
    if any(m in model for m in skip_models):
        return True

    # Skip if all entities are purely virtual (no physical representation)
    if entities:
        entity_domains = {
            ent.get("entity_id", "").split(".")[0]
            for ent in entities if ent.get("entity_id")
        }
        virtual_only = {
            "automation", "script", "scene", "input_boolean",
            "input_number", "input_text", "input_select", "input_datetime",
            "input_button", "counter", "timer", "schedule", "person",
            "zone", "tag", "calendar", "todo", "weather",
        }
        if entity_domains and entity_domains <= virtual_only:
            return True

    return False


async def import_ha_devices(
    progress_cb: "callable | None" = None,
    *,
    selected_ids: "set[str] | list[str] | None" = None,
    decline_unselected: bool = False,
    offered_ids: "set[str] | list[str] | None" = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """
    Import all HA devices into the Geräteverwaltung database.

    - Fetches device + entity registries via WebSocket
    - Filters out non-physical devices (automations, helpers, services)
    - Maps HA fields to Geräteverwaltung fields using 50+ integration mappings
    - Deduplicates by ha_device_id (skips already imported devices)
    - Returns import statistics

    v2.5.3: ``progress_cb(stage: str, current: int, total: int)`` is called
    at every meaningful milestone so a background-task wrapper can surface
    live progress to the frontend. The Forum-reported 502 Bad Gateway on
    large setups (388 devices) came from a purely synchronous call that
    blocked the HTTP response past the HA Ingress timeout — this decouples
    the long work from the HTTP request.

    v3.2.0 (Roadmap Nr. 32, GitHub #28):
    - HA-Geraete aus ``import_exclusions`` (bewusst geloescht oder in der
      Vorschau abgewaehlt) werden uebersprungen (``skipped_excluded``).
    - ``dry_run=True`` schreibt nichts und liefert unter ``candidates`` die
      Geraete, die ein Import neu anlegen wuerde -- fuer die Vorschau.
    - ``selected_ids``: nur diese HA-IDs neu anlegen. Mit
      ``decline_unselected=True`` werden die nicht angehakten Kandidaten
      ausgeschlossen, damit sie beim naechsten Import nicht wieder auftauchen.
    - ``offered_ids``: die HA-IDs, die die Vorschau gezeigt hat. Ist die Liste
      gesetzt, wird nur ausgeschlossen, was der Nutzer gesehen und abgewaehlt
      hat. Ein Geraet, das erst zwischen Vorschau und Import in HA auftaucht,
      wird nur uebersprungen, nicht stillschweigend ausgeschlossen.
    """
    from app.services import import_exclusions

    selected = set(selected_ids) if selected_ids is not None else None
    offered = set(offered_ids) if offered_ids is not None else None
    def _report(stage: str, current: int = 0, total: int = 0) -> None:
        if progress_cb:
            try:
                progress_cb(stage, current, total)
            except Exception:
                pass  # progress reporting must never break the import

    _report("fetching_registry")

    # Respect the user's auto-categorize preference.
    from app.routers.settings import get_bool_setting
    auto_categorize = get_bool_setting("auto_categorize", True)

    # Fetch all data from HA
    ha_devices = await get_ha_device_registry()
    ha_entities = await get_ha_entity_registry()
    ha_areas = await get_areas()

    if not ha_devices:
        return {"status": "error", "message": "Could not fetch HA device registry", "imported": 0}

    # Build area name lookup
    area_lookup = {a["area_id"]: a for a in ha_areas}

    # Gateways first — child devices are resolved against them (GitHub #24).
    bridge_networks = build_mqtt_bridge_networks(ha_devices)

    # Build entity lookup: device_id → [entities]
    entity_map: dict[str, list[dict]] = {}
    for ent in ha_entities:
        did = ent.get("device_id")
        if did:
            entity_map.setdefault(did, []).append(ent)

    # Build config_entry → domain lookup from entities
    config_entry_domains: dict[str, str] = {}
    for ent in ha_entities:
        ce = ent.get("config_entry_id")
        platform = ent.get("platform")
        if ce and platform:
            config_entry_domains[ce] = platform

    # Get existing devices to check for duplicates
    with get_db() as conn:
        existing = dicts_from_rows(
            conn.execute(
                "SELECT uuid, ha_device_id, seriennummer, mac_adresse FROM devices "
                "WHERE ha_device_id IS NOT NULL AND deleted_at IS NULL"
            ).fetchall()
        )
        alias_rows = conn.execute("SELECT ha_device_id, device_uuid FROM device_aliases").fetchall()
        excluded = import_exclusions.excluded_ids(conn)
    existing_ids = {d["ha_device_id"] for d in existing}
    existing_by_ha_id = {d["ha_device_id"]: d for d in existing}
    # v3.1.0 (Roadmap Nr. 12): bekannte Zweit-IDs nicht erneut anlegen.
    alias_ids = {r["ha_device_id"] for r in alias_rows}
    existing_ids |= alias_ids

    # v3.1.0 (Roadmap Nr. 12): Registry-Eintraege mit gleicher MAC/IEEE aus
    # verschiedenen Konfigurationseintraegen sind dasselbe Geraet. Der Eintrag
    # der steuernden Integration (kein Tracker, mehr Entities) wird importiert,
    # die anderen werden Alias. Massstab ist der Konfigurationseintrag, nicht
    # der Integrationsname: Box-Test 04.10.2026 -- drei FRITZ!Boxen im Mesh
    # melden dasselbe Handy dreimal, alle mit Integration "fritz". Gleiche
    # Kennung innerhalb *eines* Eintrags bleibt dagegen unangetastet.
    from app.services.merge import connection_keys

    integ_of = {d.get("id"): _resolve_primary_integration(d, config_entry_domains) for d in ha_devices}

    def _entry_of(d: dict) -> str | None:
        return d.get("primary_config_entry") or next(iter(d.get("config_entries") or []), None)

    by_key: dict[str, list[dict]] = {}
    for d in ha_devices:
        for key in connection_keys(d):
            by_key.setdefault(key, []).append(d)
    alias_of: dict[str, str] = {}
    for group in by_key.values():
        if len({_entry_of(d) for d in group}) < 2:
            continue
        primary = min(group, key=lambda d: (
            integ_of.get(d.get("id")) in TRACKER_INTEGRATIONS,
            -len(entity_map.get(d.get("id"), [])),
            d.get("id") or "",
        ))
        for d in group:
            if d is not primary and _entry_of(d) != _entry_of(primary):
                alias_of.setdefault(d.get("id"), primary.get("id"))
    # Hauptgeraete zuerst, damit ihre Inventar-UUID steht, wenn der Zwilling kommt.
    ha_devices = sorted(ha_devices, key=lambda d: d.get("id") in alias_of)
    imported_by_ha_id: dict[str, str] = {}

    imported = 0
    aliased = 0
    backfilled = 0
    skipped_duplicates = 0
    skipped_no_name = 0
    skipped_non_physical = 0
    skipped_excluded = 0
    skipped_unselected = 0
    declined = 0
    candidates: list[dict] = []
    errors: list[dict] = []

    total = len(ha_devices)
    logger.info("HA import starting: %d HA devices to process", total)
    _report("processing", 0, total)

    with get_db() as conn:
        for idx, dev in enumerate(ha_devices):
            # Progress log every 50 devices (helps diagnose where imports hang on large setups)
            if idx > 0 and idx % 50 == 0:
                logger.info(
                    "HA import progress: %d/%d processed (imported=%d, dup=%d, non_phys=%d, err=%d)",
                    idx, total, imported, skipped_duplicates, skipped_non_physical, len(errors),
                )
                _report("processing", idx, total)

            # Per-device try/except so one broken device cannot abort the whole import
            try:
                device_id = dev.get("id", "")
                name = dev.get("name_by_user") or dev.get("name") or ""

                # Skip devices without a name
                if not name or name.strip() == "":
                    skipped_no_name += 1
                    continue

                # v3.2.0 (GitHub #28): bewusst entfernt -> draussen lassen.
                if device_id in excluded and device_id not in existing_ids:
                    skipped_excluded += 1
                    continue

                # v3.1.0 (Roadmap Nr. 12): Zwilling eines Geraets, das schon im
                # Inventar steht -> nur als Alias vermerken.
                if device_id in alias_of and device_id not in existing_ids:
                    primary_id = alias_of[device_id]
                    target_uuid = imported_by_ha_id.get(primary_id) or (
                        existing_by_ha_id.get(primary_id) or {}
                    ).get("uuid")
                    if target_uuid and dry_run:
                        aliased += 1
                        continue
                    if target_uuid:
                        conn.execute(
                            "INSERT OR IGNORE INTO device_aliases (device_uuid, ha_device_id, integration) "
                            "VALUES (?, ?, ?)",
                            (target_uuid, device_id, integ_of.get(device_id)),
                        )
                        existing_ids.add(device_id)
                        aliased += 1
                        continue

                # Skip duplicates (already imported)
                if device_id in existing_ids:
                    skipped_duplicates += 1
                    # v3.1.0 (GitHub #25): Bestandsgeraete bekommen Seriennummer
                    # und MAC nachgetragen -- nur leere Felder, Handeingaben
                    # bleiben unangetastet.
                    row = existing_by_ha_id.get(device_id)
                    if row is None or dry_run:
                        continue  # bekannter Alias bzw. Vorschau schreibt nichts
                    serial, mac = _device_identity(dev)
                    felder: dict[str, str] = {}
                    if serial and not row.get("seriennummer"):
                        felder["seriennummer"] = serial
                    if mac and not row.get("mac_adresse"):
                        felder["mac_adresse"] = mac
                    if felder:
                        from app.services.history import log_changes
                        sets = ", ".join(f"{k} = ?" for k in felder)
                        conn.execute(
                            f"UPDATE devices SET {sets}, sync_version = sync_version + 1, "
                            "updated_at = datetime('now') WHERE uuid = ?",
                            [*felder.values(), row["uuid"]],
                        )
                        log_changes(conn, row["uuid"], {k: row.get(k) for k in felder},
                                    felder, source="ha_import")
                        backfilled += 1
                    continue

                # Get entities for this device
                device_entities = entity_map.get(device_id, [])

                # Determine integration domain. Prefer the device's primary
                # config entry and demote passive trackers (see
                # ``_resolve_primary_integration``).
                integration_domain = _resolve_primary_integration(
                    dev, config_entry_domains
                )

                # Skip non-physical devices (automations, helpers, services, etc.)
                if _is_non_physical_device(dev, device_entities, integration_domain):
                    skipped_non_physical += 1
                    continue

                # Determine device type. When the user disabled auto-categorisation
                # (settings.auto_categorize = false) we leave everything as
                # "Sonstiges" and let them assign types manually.
                if not auto_categorize:
                    device_type = "Sonstiges"
                else:
                    device_type, _evidence = classify_device(dev, device_entities, integration_domain)

                # Map area
                area_id = dev.get("area_id")
                area_name = area_lookup.get(area_id, {}).get("name") if area_id else None
                floor_id = area_lookup.get(area_id, {}).get("floor_id") if area_id else None

                # Map primary entity - prefer the most representative one
                # Priority: switch > light > cover > climate > media_player > sensor > binary_sensor > rest
                primary_entity = None
                if device_entities:
                    domain_priority = [
                        "switch", "light", "cover", "climate", "fan", "lock",
                        "media_player", "camera", "vacuum", "lawn_mower",
                        "alarm_control_panel", "remote", "valve", "humidifier",
                        "sensor", "binary_sensor", "number", "select",
                    ]
                    sorted_entities = sorted(
                        device_entities,
                        key=lambda e: next(
                            (i for i, d in enumerate(domain_priority)
                             if e.get("entity_id", "").startswith(d + ".")),
                            len(domain_priority),
                        ),
                    )
                    primary_entity = sorted_entities[0]["entity_id"]

                # Network type
                network = _guess_network(integration_domain, dev, bridge_networks)
                power = _guess_power_source(device_entities, integration_domain)

                # Safely convert fields that might be lists
                sw_version = dev.get("sw_version")
                if isinstance(sw_version, list):
                    sw_version = ", ".join(str(v) for v in sw_version) if sw_version else None
                model = dev.get("model")
                if isinstance(model, list):
                    model = ", ".join(str(m) for m in model) if model else None
                manufacturer = dev.get("manufacturer")
                if isinstance(manufacturer, list):
                    manufacturer = ", ".join(str(m) for m in manufacturer) if manufacturer else None

                serial, mac = _device_identity(dev)

                # v3.2.0 (GitHub #28): Vorschau und Auswahl.
                if dry_run:
                    candidates.append({
                        "ha_device_id": str(device_id),
                        "bezeichnung": str(name),
                        "typ": str(device_type),
                        "hersteller": str(manufacturer) if manufacturer else None,
                        "modell": str(model) if model else None,
                        "standort_name": str(area_name) if area_name else None,
                        "integration": str(integration_domain) if integration_domain else None,
                    })
                    imported_by_ha_id[str(device_id)] = "(vorschau)"
                    continue
                if selected is not None and str(device_id) not in selected:
                    skipped_unselected += 1
                    if decline_unselected and (offered is None or str(device_id) in offered):
                        import_exclusions.decline(conn, str(device_id), str(name))
                        excluded.add(str(device_id))
                        declined += 1
                    continue

                # Build device record
                uuid = uuid4().hex
                conn.execute(
                    """INSERT INTO devices (
                        uuid, typ, bezeichnung, modell, hersteller,
                        standort_area_id, standort_name, standort_floor_id,
                        firmware, integration, netzwerk, stromversorgung,
                        seriennummer, mac_adresse,
                        ha_device_id, ha_entity_id, fest_verbaut,
                        sync_version
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
                    (
                        uuid,
                        str(device_type),
                        str(name),
                        str(model) if model else None,
                        str(manufacturer) if manufacturer else None,
                        str(area_id) if area_id else None,
                        str(area_name) if area_name else None,
                        str(floor_id) if floor_id else None,
                        str(sw_version) if sw_version else None,
                        str(integration_domain) if integration_domain else "Sonstiges",
                        str(network) if network else None,
                        power,
                        serial,
                        mac,
                        str(device_id),
                        str(primary_entity) if primary_entity else None,
                        guess_fest_verbaut(str(device_type), power, str(name), str(model) if model else None),
                    ),
                )
                imported += 1
                imported_by_ha_id[str(device_id)] = uuid
            except Exception as e:
                # Log the bad device and keep going so a single broken record
                # does not kill an import of 500+ devices.
                err_name = dev.get("name_by_user") or dev.get("name") or dev.get("id") or "<unknown>"
                logger.warning(
                    "HA import: skipping device '%s' due to error: %s: %s",
                    err_name, type(e).__name__, e,
                )
                errors.append({
                    "device": str(err_name),
                    "error_type": type(e).__name__,
                    "error": str(e),
                })

    if dry_run:
        candidates.sort(key=lambda c: ((c["standort_name"] or "~").lower(), c["bezeichnung"].lower()))
        return {
            "status": "ok",
            "dry_run": True,
            "candidates": candidates,
            "skipped_duplicates": skipped_duplicates,
            "skipped_excluded": skipped_excluded,
            "aliased_twins": aliased,
            "skipped_no_name": skipped_no_name,
            "skipped_non_physical": skipped_non_physical,
            "error_count": len(errors),
            "total_ha_devices": total,
        }

    # v2.5.0: Second pass — populate ``parent_uuid`` using HA's ``via_device_id``.
    # HA sets via_device_id on sub-devices (e.g. Shelly channels point to the
    # Shelly main device). After all rows are inserted, we can resolve the
    # inventory UUID of each parent and wire the relationship.
    # v2.5.3: the loop variable was ``devices`` — a NameError in Python since
    # the local name was never bound. Fixed to ``ha_devices`` (the registry
    # list) so parent-child links actually get written on import.
    _report("linking_parents", total, total)
    linked_parents = 0
    unlinked_parents = 0
    with get_db() as conn:
        # Map ha_device_id -> inventory uuid for every imported device.
        rows = dicts_from_rows(conn.execute(
            "SELECT uuid, ha_device_id FROM devices "
            "WHERE ha_device_id IS NOT NULL AND deleted_at IS NULL"
        ).fetchall())
        ha_id_to_uuid = {r["ha_device_id"]: r["uuid"] for r in rows}
        # v3.1.0: Zweit-IDs zusammengefuehrter Geraete zeigen auf das Ziel. Box-
        # Test 04.10.2026: 73 Geraete hatten als via_device den FRITZ!Box-Eintrag
        # der Integration fritz, der als Alias im UPnP-Eintrag aufgegangen war --
        # ohne diese Zuordnung blieb ihre Router-Verknuepfung stehen.
        for r in conn.execute("SELECT ha_device_id, device_uuid FROM device_aliases").fetchall():
            ha_id_to_uuid.setdefault(r["ha_device_id"], r["device_uuid"])

        for dev in ha_devices:
            via = dev.get("via_device_id")
            if not via:
                continue
            dev_id = dev.get("id")
            if not dev_id:
                continue
            parent_uuid = ha_id_to_uuid.get(via)
            child_uuid = ha_id_to_uuid.get(dev_id)
            # v3.1.0 (Box-Test 04.10.2026): FRITZ!Box/UPnP tragen jedes Geraet
            # im Netz als via_device ein -- 85 Geraete standen als "Teil von
            # Basis-FB6660", darunter Klingel, Maehroboter und Handys, und
            # verschwanden im Filter "Nur Hauptgeraete". Ein Netzwerk-
            # Beobachter ist kein Elterngeraet; bestehende Verknuepfungen
            # dieser Art werden geloest.
            if integ_of.get(via) in TOPOLOGY_INTEGRATIONS:
                if parent_uuid and child_uuid:
                    # sync_version mitzaehlen, sonst behaelt die App im
                    # Browser ihren alten Stand (Box-Test preview.5).
                    cur = conn.execute(
                        "UPDATE devices SET parent_uuid = NULL, sync_version = sync_version + 1, "
                        "updated_at = datetime('now') WHERE uuid = ? AND parent_uuid = ?",
                        (child_uuid, parent_uuid),
                    )
                    unlinked_parents += cur.rowcount
                continue
            if parent_uuid and child_uuid and parent_uuid != child_uuid:
                cur = conn.execute(
                    "UPDATE devices SET parent_uuid = ?, sync_version = sync_version + 1, "
                    "updated_at = datetime('now') WHERE uuid = ? "
                    "AND (parent_uuid IS NULL OR parent_uuid != ?)",
                    (parent_uuid, child_uuid, parent_uuid),
                )
                if cur.rowcount > 0:
                    linked_parents += 1

    logger.info(
        "HA import done: %d imported, %d duplicates, %d non-physical, %d errors, "
        "%d parent-child links (of %d total)",
        imported, skipped_duplicates, skipped_non_physical, len(errors),
        linked_parents, total,
    )

    return {
        "status": "ok",
        "imported": imported,
        "skipped_duplicates": skipped_duplicates,
        "backfilled_identity": backfilled,
        "aliased_twins": aliased,
        "skipped_no_name": skipped_no_name,
        "skipped_non_physical": skipped_non_physical,
        "skipped_excluded": skipped_excluded,
        "skipped_unselected": skipped_unselected,
        "declined": declined,
        "parent_links": linked_parents,
        "parent_links_removed": unlinked_parents,
        "errors": errors[:20],  # cap at 20 entries so response stays reasonable
        "error_count": len(errors),
        "total_ha_devices": total,
    }
