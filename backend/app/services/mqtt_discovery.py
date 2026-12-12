"""MQTT Discovery service for publishing inventory devices to Home Assistant.

Publishes MQTT auto-discovery messages so that HA creates entities
for each inventory device (warranty sensor, purchase date, etc.).
Works with any MQTT broker (HA core-mosquitto add-on or external broker).
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
from datetime import date, datetime

import aiomqtt

from app.config import settings

logger = logging.getLogger(__name__)

DISCOVERY_PREFIX = "homeassistant"
# v3.0.0: Der Node-Name in den Discovery-Topics ist konfigurierbar geworden.
# Grund: Das Preview-Add-on laeuft parallel zur stabilen Installation auf
# derselben HA-Instanz. Mit festem Namen wuerden beide dieselben retained
# Topics beschreiben — und "Discovery aufraeumen" in der Preview haette die
# Geraete der Produktivinstallation mitgeloescht.
# Der Default bleibt "geraeteverwaltung", Bestandsinstallationen aendern sich
# also nicht. Der Self-Import-Filter (v2.5.2) prueft weiter auf das Praefix
# "geraeteverwaltung", das beide Varianten abdeckt.
STATE_PREFIX = settings.MQTT_NODE_ID


def _connect_kwargs() -> dict:
    """Build aiomqtt connect kwargs from current settings."""
    kwargs: dict = {
        "hostname": settings.MQTT_HOST,
        "port": settings.MQTT_PORT,
    }
    if settings.MQTT_USER:
        kwargs["username"] = settings.MQTT_USER
        kwargs["password"] = settings.MQTT_PASSWORD
    if settings.MQTT_CLIENT_ID:
        # aiomqtt 2.x passes this to paho as client_id
        kwargs["identifier"] = settings.MQTT_CLIENT_ID
    return kwargs


def _broker_descr() -> str:
    user = settings.MQTT_USER or "anonymous"
    cid = settings.MQTT_CLIENT_ID or "auto"
    return f"{settings.MQTT_HOST}:{settings.MQTT_PORT} (user={user}, client_id={cid})"


async def test_connection(timeout: float = 5.0) -> dict:
    """Attempt an MQTT connect AND a publish to the discovery prefix.

    Two-step diagnostic:
      1. connect (TCP + auth) — reveals wrong host/port/credentials
      2. publish a no-op retained message to homeassistant/sensor/geraeteverwaltung/_probe/config
         — reveals broker ACLs that allow connect but block publishing to the
         discovery prefix (the exact failure mode that makes the "Test" button
         show OK while the actual sync publishes nothing).

    Returns a dict:
      {ok: bool, broker: str, client_id: str, connect_ok: bool, publish_ok: bool,
       error?: str, error_type?: str, hint?: str}
    """
    descr = _broker_descr()
    cid = settings.MQTT_CLIENT_ID or "auto"
    probe_topic = f"{DISCOVERY_PREFIX}/sensor/{STATE_PREFIX}/_probe/config"

    try:
        async def _connect_and_publish():
            async with aiomqtt.Client(**_connect_kwargs()) as client:
                # Empty retained payload = noop delete, safe to send
                # and also validates publish ACL on the discovery prefix.
                # QoS 1 is required so we get a PUBACK back — with MQTT v5
                # Mosquitto returns reason code "Not Authorized" (0x87) if an
                # ACL rejects the publish, which paho surfaces as an exception.
                # QoS 0 would silently succeed even when the broker drops it.
                await client.publish(probe_topic, b"", qos=1, retain=True)
                return True

        await asyncio.wait_for(_connect_and_publish(), timeout=timeout)
        logger.info("MQTT connect+publish OK: %s", descr)
        return {"ok": True, "broker": descr, "client_id": cid,
                "connect_ok": True, "publish_ok": True}
    except asyncio.TimeoutError:
        msg = f"timeout after {timeout:.0f}s"
        logger.warning("MQTT test FAILED (%s): %s", descr, msg)
        return {"ok": False, "broker": descr, "client_id": cid,
                "connect_ok": False, "publish_ok": False,
                "error": msg, "error_type": "TimeoutError",
                "hint": _error_hint("TimeoutError", msg, connect_ok=False)}
    except Exception as e:
        err_type = type(e).__name__
        msg = str(e) or repr(e)
        # Distinguish connect vs publish failure by retrying connect alone.
        connect_ok = False
        try:
            async def _connect_only():
                async with aiomqtt.Client(**_connect_kwargs()):
                    return True
            await asyncio.wait_for(_connect_only(), timeout=timeout)
            connect_ok = True
        except Exception:
            pass

        if connect_ok:
            logger.warning("MQTT publish FAILED (%s): %s: %s (connect itself OK — likely ACL)",
                           descr, err_type, msg)
            return {"ok": False, "broker": descr, "client_id": cid,
                    "connect_ok": True, "publish_ok": False,
                    "error": msg, "error_type": err_type,
                    "hint": _error_hint(err_type, msg, connect_ok=True)}
        logger.warning("MQTT connect FAILED (%s): %s: %s", descr, err_type, msg)
        return {"ok": False, "broker": descr, "client_id": cid,
                "connect_ok": False, "publish_ok": False,
                "error": msg, "error_type": err_type,
                "hint": _error_hint(err_type, msg, connect_ok=False)}


def _error_hint(err_type: str, msg: str, connect_ok: bool) -> str:
    """Map a raw exception to a short, actionable troubleshooting hint.

    Returns an i18n key (see settings.mqttHint*). Frontend resolves it.
    """
    m = (msg or "").lower()
    t = (err_type or "").lower()
    if "timeout" in t or "timeout" in m:
        return "settings.mqttHintTimeout"
    if "not authori" in m or "unauthori" in m or "bad user" in m or "auth" in m:
        return "settings.mqttHintAuth"
    if "refused" in m or "connection refused" in m:
        return "settings.mqttHintRefused"
    if "name or service" in m or "nodename nor servname" in m or "getaddrinfo" in m:
        return "settings.mqttHintDns"
    if connect_ok:
        # Connect OK but publish blocked → broker ACL on discovery prefix.
        return "settings.mqttHintAcl"
    return "settings.mqttHintGeneric"


def _slugify(text: str) -> str:
    """Convert text to a safe slug for MQTT topics and entity IDs."""
    import re
    slug = text.lower().strip()
    slug = re.sub(r"[äÄ]", "ae", slug)
    slug = re.sub(r"[öÖ]", "oe", slug)
    slug = re.sub(r"[üÜ]", "ue", slug)
    slug = re.sub(r"[ß]", "ss", slug)
    slug = re.sub(r"[^a-z0-9]+", "_", slug)
    return slug.strip("_")[:64]


def _warranty_days(garantie_bis: str | None) -> int | None:
    """Calculate days until warranty expires. None if no date set."""
    if not garantie_bis:
        return None
    try:
        exp = date.fromisoformat(garantie_bis)
        return (exp - date.today()).days
    except (ValueError, TypeError):
        return None


# v3.1.0 (Roadmap Nr. 2 / GitHub #27): Ruecklink aus der HA-Geraeteseite in
# die App. Der Slug des Add-ons (bei Store-Add-ons mit Repo-Praefix, z. B.
# "a0d7b954_geraeteverwaltung") kommt vom Supervisor; ohne Supervisor
# (Standalone/Tests) gibt es keinen Link.
_addon_slug: str | None = None
_addon_slug_checked = False


async def ensure_addon_slug() -> str | None:
    global _addon_slug, _addon_slug_checked
    if _addon_slug_checked:
        return _addon_slug
    token = os.environ.get("SUPERVISOR_TOKEN")
    if token:
        try:
            import aiohttp

            async with aiohttp.ClientSession() as session:
                async with session.get(
                    "http://supervisor/addons/self/info",
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=aiohttp.ClientTimeout(total=10),
                ) as resp:
                    if resp.status == 200:
                        data = (await resp.json()).get("data") or {}
                        _addon_slug = data.get("slug") or None
        except Exception:
            logger.warning("Add-on-Slug ueber den Supervisor nicht ermittelbar", exc_info=True)
        if not _addon_slug:
            # Rueckfall: Der Supervisor benennt den Container nach dem Slug,
            # nur der Trenner nach dem Repo-Praefix wird zum Bindestrich
            # ("a0d7b954-geraeteverwaltung"; ein lokales Add-on mit Slug
            # "local_geraeteverwaltung-test" heisst "local-geraeteverwaltung-test").
            host = os.environ.get("HOSTNAME", "")
            if "geraeteverwaltung" in host:
                _addon_slug = host.replace("-", "_", 1)
    _addon_slug_checked = True
    return _addon_slug


def configuration_url(device_uuid: str) -> str | None:
    """``homeassistant://``-Link, den HA als "Besuchen" auf der Geraeteseite
    zeigt. Die App liest die Route-Endung beim Start (home-assistant/properties)
    und oeffnet das Geraet."""
    if not _addon_slug:
        return None
    return f"homeassistant://app/{_addon_slug}/devices/{device_uuid}"


def _device_info(device: dict) -> dict:
    """Build HA device info block from inventory device."""
    info: dict = {
        "identifiers": [f"{STATE_PREFIX}_{device['uuid']}"],
        "name": device.get("bezeichnung") or "Unknown Device",
        "via_device": f"{STATE_PREFIX}_hub",
    }
    url = configuration_url(device["uuid"])
    if url:
        info["configuration_url"] = url
    if device.get("hersteller"):
        info["manufacturer"] = device["hersteller"]
    if device.get("modell"):
        info["model"] = device["modell"]
    if device.get("firmware"):
        info["sw_version"] = device["firmware"]
    return info


def _build_discovery_messages(device: dict) -> list[tuple[str, dict]]:
    """Build all MQTT discovery config messages for a device.

    Returns list of (topic, payload) tuples.
    """
    uuid = device["uuid"]
    dev_info = _device_info(device)
    state_topic = f"{STATE_PREFIX}/{uuid}/state"
    messages: list[tuple[str, dict]] = []

    # --- Sensor: Warranty expiry date ---
    if device.get("garantie_bis"):
        messages.append((
            f"{DISCOVERY_PREFIX}/sensor/{STATE_PREFIX}/{uuid}_warranty/config",
            {
                "name": "Warranty expires",
                "unique_id": f"gv_{uuid}_warranty",
                "state_topic": state_topic,
                "value_template": "{{ value_json.garantie_bis }}",
                "icon": "mdi:shield-check",
                "device": dev_info,
            },
        ))

    # --- Sensor: Days until warranty expires ---
    if device.get("garantie_bis"):
        messages.append((
            f"{DISCOVERY_PREFIX}/sensor/{STATE_PREFIX}/{uuid}_warranty_days/config",
            {
                "name": "Warranty days remaining",
                "unique_id": f"gv_{uuid}_warranty_days",
                "state_topic": state_topic,
                "value_template": "{{ value_json.warranty_days }}",
                "unit_of_measurement": "d",
                "icon": "mdi:calendar-clock",
                "device": dev_info,
            },
        ))

    # --- Binary Sensor: Warranty active ---
    if device.get("garantie_bis"):
        messages.append((
            f"{DISCOVERY_PREFIX}/binary_sensor/{STATE_PREFIX}/{uuid}_warranty_active/config",
            {
                "name": "Warranty active",
                "unique_id": f"gv_{uuid}_warranty_active",
                "state_topic": state_topic,
                "value_template": "{{ 'ON' if value_json.warranty_active else 'OFF' }}",
                "device_class": "safety",
                "icon": "mdi:shield-alert",
                "device": dev_info,
            },
        ))

    # --- Sensor: Purchase date ---
    if device.get("anschaffungsdatum"):
        messages.append((
            f"{DISCOVERY_PREFIX}/sensor/{STATE_PREFIX}/{uuid}_purchase/config",
            {
                "name": "Purchase date",
                "unique_id": f"gv_{uuid}_purchase",
                "state_topic": state_topic,
                "value_template": "{{ value_json.anschaffungsdatum }}",
                "icon": "mdi:cart",
                "device": dev_info,
            },
        ))

    # --- Sensor: Device type ---
    messages.append((
        f"{DISCOVERY_PREFIX}/sensor/{STATE_PREFIX}/{uuid}_type/config",
        {
            "name": "Device type",
            "unique_id": f"gv_{uuid}_type",
            "state_topic": state_topic,
            "value_template": "{{ value_json.typ }}",
            # v3.1.0 (Roadmap Nr. 1, Forum #70/#74): gepflegte Angaben als
            # Attribute -- Notizen sprengen sonst die 255 Zeichen eines Zustands.
            "json_attributes_topic": state_topic,
            "json_attributes_template": "{{ value_json.details | tojson }}",
            "icon": "mdi:devices",
            "device": dev_info,
        },
    ))

    # --- Sensor: Location ---
    if device.get("standort_name"):
        messages.append((
            f"{DISCOVERY_PREFIX}/sensor/{STATE_PREFIX}/{uuid}_location/config",
            {
                "name": "Location",
                "unique_id": f"gv_{uuid}_location",
                "state_topic": state_topic,
                "value_template": "{{ value_json.standort_name }}",
                "icon": "mdi:map-marker",
                "device": dev_info,
            },
        ))

    return messages


def _build_state_payload(device: dict) -> dict:
    """Build the state JSON payload for a device."""
    days = _warranty_days(device.get("garantie_bis"))
    return {
        "typ": device.get("typ", ""),
        "bezeichnung": device.get("bezeichnung", ""),
        "hersteller": device.get("hersteller", ""),
        "modell": device.get("modell", ""),
        "standort_name": device.get("standort_name", ""),
        "garantie_bis": device.get("garantie_bis", ""),
        "anschaffungsdatum": device.get("anschaffungsdatum", ""),
        "warranty_days": days if days is not None else -1,
        "warranty_active": days is not None and days >= 0,
        "seriennummer": device.get("seriennummer", ""),
        "ip_adresse": device.get("ip_adresse", ""),
        "firmware": device.get("firmware", ""),
        "integration": device.get("integration", ""),
        "netzwerk": device.get("netzwerk", ""),
        # v3.1.0 (Roadmap Nr. 1): Attribute der "Device type"-Entity. Leere
        # Werte fallen weg, damit die Attributliste in HA lesbar bleibt.
        "details": {
            k: v for k, v in {
                "standort": device.get("standort_name"),
                "seriennummer": device.get("seriennummer"),
                "stromversorgung": device.get("stromversorgung"),
                "funktion": device.get("funktion"),
                "anmerkungen": device.get("anmerkungen"),
                "ohne_ha": device.get("ohne_ha"),
                "ohne_ha_hinweis": device.get("ohne_ha_hinweis"),
                "schalter_gebrueckt": device.get("schalter_gebrueckt"),
                "schalter_gebrueckt_hinweis": device.get("schalter_gebrueckt_hinweis"),
                "inventarnummer": device.get("inventarnummer"),
                "fest_verbaut": device.get("fest_verbaut"),
                "external_url": device.get("external_url"),
                "fotos": (device["photos_count"] if "photos_count" in device
                          else len(device.get("photos") or [])) or None,
                "einbauort_bilder": device.get("attachments_count") or None,
            }.items() if v not in (None, "")
        },
    }


async def republish_device_id(device_id: int) -> None:
    """v3.1.0: nach Foto-/Einbauort-Bild-Aenderungen die Zaehler in HA nachziehen."""
    if not settings.MQTT_DISCOVERY_ENABLED:
        return
    try:
        from app.database import dicts_from_rows, get_db

        with get_db() as conn:
            rows = dicts_from_rows(conn.execute(
                "SELECT * FROM devices WHERE id = ? AND deleted_at IS NULL", (device_id,),
            ).fetchall())
        if rows:
            await publish_device(rows[0])
    except Exception as e:  # Veroeffentlichung ist Beiwerk, die Aenderung selbst ist gespeichert
        logger.warning("MQTT republish for device %s failed: %s", device_id, e)


async def publish_device(device: dict) -> bool:
    """Publish MQTT discovery + state for a single device."""
    if not settings.MQTT_DISCOVERY_ENABLED:
        return False

    await ensure_addon_slug()
    if device.get("id") is not None and (
        "attachments_count" not in device or ("photos" not in device and "photos_count" not in device)
    ):
        # Zeilen aus "Alle Geraete synchronisieren" kommen ohne Fotos/Zaehler;
        # ohne Nachladen fehlten die Attribute "fotos"/"einbauort_bilder" in HA.
        try:
            from app.database import get_db

            with get_db() as conn:
                extra = {}
                if "attachments_count" not in device:
                    extra["attachments_count"] = conn.execute(
                        "SELECT COUNT(*) FROM attachments WHERE device_id = ? AND deleted_at IS NULL",
                        (device["id"],),
                    ).fetchone()[0]
                if "photos" not in device:
                    extra["photos_count"] = conn.execute(
                        "SELECT COUNT(*) FROM photos WHERE device_id = ? AND deleted_at IS NULL",
                        (device["id"],),
                    ).fetchone()[0]
                device = {**device, **extra}
        except Exception:
            pass  # Zaehler ist Beiwerk, die Veroeffentlichung geht vor
    try:
        async with aiomqtt.Client(**_connect_kwargs()) as client:
            # Publish discovery configs (retained)
            for topic, payload in _build_discovery_messages(device):
                await client.publish(
                    topic,
                    json.dumps(payload),
                    retain=True,
                )

            # Publish state (retained)
            state_topic = f"{STATE_PREFIX}/{device['uuid']}/state"
            await client.publish(
                state_topic,
                json.dumps(_build_state_payload(device)),
                retain=True,
            )

        logger.info("MQTT discovery published for device %s", device.get("bezeichnung"))
        return True

    except Exception as e:
        logger.warning(
            "MQTT publish failed for %s @ %s: %s: %s",
            device.get("uuid"), _broker_descr(), type(e).__name__, e,
        )
        return False


async def remove_device(device_uuid: str) -> bool:
    """Remove MQTT discovery messages for a device (empty payload = delete)."""
    if not settings.MQTT_DISCOVERY_ENABLED:
        return False

    try:
        # All possible entity suffixes
        suffixes = [
            ("sensor", "warranty"),
            ("sensor", "warranty_days"),
            ("sensor", "purchase"),
            ("sensor", "type"),
            ("sensor", "location"),
            ("binary_sensor", "warranty_active"),
        ]

        async with aiomqtt.Client(**_connect_kwargs()) as client:
            for component, suffix in suffixes:
                topic = f"{DISCOVERY_PREFIX}/{component}/{STATE_PREFIX}/{device_uuid}_{suffix}/config"
                await client.publish(topic, b"", retain=True)

            # Clear state
            await client.publish(
                f"{STATE_PREFIX}/{device_uuid}/state", b"", retain=True
            )

        logger.info("MQTT discovery removed for device %s", device_uuid)
        return True

    except Exception as e:
        logger.warning(
            "MQTT remove failed for %s @ %s: %s: %s",
            device_uuid, _broker_descr(), type(e).__name__, e,
        )
        return False


# Entity suffixes that publish_device emits — kept as a single source of
# truth so remove_device, purge_discovery and the discovery probe agree on
# what topics belong to us.
_ENTITY_SUFFIXES: list[tuple[str, str]] = [
    ("sensor", "warranty"),
    ("sensor", "warranty_days"),
    ("sensor", "purchase"),
    ("sensor", "type"),
    ("sensor", "location"),
    ("binary_sensor", "warranty_active"),
]

# UUID = 32 hex chars (uuid4().hex). Anything before that prefix in an
# entity-id is suspect.
_UUID_LEN = 32


async def _publish_remove(client: aiomqtt.Client, device_uuid: str) -> None:
    """Empty retained payload on every entity-config + state topic."""
    for component, suffix in _ENTITY_SUFFIXES:
        topic = (
            f"{DISCOVERY_PREFIX}/{component}/{STATE_PREFIX}/"
            f"{device_uuid}_{suffix}/config"
        )
        await client.publish(topic, b"", retain=True)
    await client.publish(
        f"{STATE_PREFIX}/{device_uuid}/state", b"", retain=True,
    )


async def purge_discovery(
    scope: str,
    active_uuids: set[str],
    collect_seconds: float = 3.0,
) -> dict:
    """Sweep ``homeassistant/+/geraeteverwaltung/+/config`` for retained
    discovery messages we previously published, and clear them.

    scope == 'orphans': clear topics whose UUID is *not* in active_uuids
        (i.e. devices that were hard-deleted while their MQTT-discovery
        topic stayed retained on the broker — this is the Forum-report
        case from a forum report).
    scope == 'all': clear every geraeteverwaltung-published topic, even
        for devices that are still in the inventory. Use this when the
        user wants to disable MQTT-Discovery completely and start clean
        — the next "Veröffentlichen"-toggle re-publish fills it back up.

    Works regardless of the current MQTT_DISCOVERY_ENABLED flag — the
    user typically toggles MQTT off *before* asking us to clean up.

    Returns a dict with `purged`, `discovered`, `scope`, `error`.
    """
    if scope not in ("orphans", "all"):
        return {"purged": 0, "discovered": 0, "scope": scope,
                "error": "scope must be 'orphans' or 'all'"}

    discovered: set[str] = set()
    try:
        async with aiomqtt.Client(**_connect_kwargs()) as client:
            # Subscribe to every config topic under our namespace. Retained
            # messages get delivered immediately on subscribe.
            sub_topic = f"{DISCOVERY_PREFIX}/+/{STATE_PREFIX}/+/config"
            await client.subscribe(sub_topic)

            # Collect for a short window — retained messages arrive in a
            # burst at subscribe time, so a few seconds is plenty.
            try:
                async with asyncio.timeout(collect_seconds):
                    async for msg in client.messages:
                        if not msg.payload:
                            # Already cleared by a previous purge. Skip.
                            continue
                        # Topic: homeassistant/<comp>/geraeteverwaltung/<entity_id>/config
                        parts = msg.topic.value.split("/")
                        if len(parts) < 5 or parts[2] != STATE_PREFIX:
                            continue
                        entity_id = parts[3]
                        if len(entity_id) < _UUID_LEN + 1:
                            continue
                        # First UUID_LEN chars are the device uuid, then "_<suffix>".
                        candidate = entity_id[:_UUID_LEN]
                        if all(c in "0123456789abcdef" for c in candidate):
                            discovered.add(candidate)
            except (asyncio.TimeoutError, TimeoutError):
                pass

            if scope == "orphans":
                to_purge = discovered - active_uuids
            else:
                to_purge = set(discovered)

            for uuid in to_purge:
                try:
                    await _publish_remove(client, uuid)
                except Exception as e:  # pragma: no cover - defensive
                    logger.warning(
                        "purge_discovery: remove failed for %s: %s",
                        uuid, e,
                    )

        logger.info(
            "purge_discovery scope=%s discovered=%d active=%d purged=%d",
            scope, len(discovered), len(active_uuids), len(to_purge),
        )
        return {
            "purged": len(to_purge),
            "discovered": len(discovered),
            "scope": scope,
        }

    except Exception as e:
        logger.warning(
            "purge_discovery failed @ %s: %s: %s",
            _broker_descr(), type(e).__name__, e,
        )
        return {
            "purged": 0,
            "discovered": len(discovered),
            "scope": scope,
            "error": f"{type(e).__name__}: {e}",
        }


async def sync_all_devices(devices: list[dict]) -> dict:
    """Publish MQTT discovery for all devices. Returns stats."""
    if not settings.MQTT_DISCOVERY_ENABLED:
        return {"published": 0, "failed": 0, "disabled": True}

    published = 0
    failed = 0

    for device in devices:
        if await publish_device(device):
            published += 1
        else:
            failed += 1

    logger.info("MQTT sync complete: %d published, %d failed", published, failed)
    return {"published": published, "failed": failed, "total": len(devices)}
