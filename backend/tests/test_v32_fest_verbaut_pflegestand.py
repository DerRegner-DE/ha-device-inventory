"""v3.2.0 (Roadmap Nr. 26 und Nr. 9): "fest verbaut" und Pflegestand.

Abgesichert wird:
  - ``fest_verbaut`` als yes/no/unbekannt ueber die API, im Verlauf, im
    Excel-Export und -Import, in den Vorlagen Rueckbau und Notfallmappe,
  - die Vorbelegung aus dem Geraetetyp: nur "yes", nur in leere Felder, nicht
    bei Batterie/Akku -- beim HA-Import und beim Neu-Kategorisieren,
  - ``reviewed`` und ``focus`` kommen am Server an (bis 3.1.1 kannte die API
    ``reviewed`` nicht, das Haekchen blieb im Browser),
  - Sammelbearbeitung setzt die drei Felder,
  - Migration einer Bestandsdatenbank,
  - zweizeilige Spaltenkoepfe im PDF.
"""

from __future__ import annotations

import asyncio
import io
import sqlite3
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def client(tmp_path, monkeypatch):
    from app.config import settings

    monkeypatch.setattr(settings, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setattr(settings, "PHOTOS_DIR", tmp_path / "photos")
    from fastapi import FastAPI
    from app.database import init_db
    from app.routers import devices, export, history, import_data

    init_db()
    app = FastAPI()
    app.include_router(devices.router, prefix="/api")
    app.include_router(export.router, prefix="/api")
    app.include_router(import_data.router, prefix="/api")
    app.include_router(history.router, prefix="/api")
    return TestClient(app)


def _create(client, name, **extra):
    r = client.post("/api/devices", json={"typ": "Sonstiges", "bezeichnung": name, **extra})
    assert r.status_code == 201, r.text
    return r.json()


def _get(client, uuid):
    r = client.get(f"/api/devices/{uuid}")
    assert r.status_code == 200, r.text
    return r.json()


# --- fest verbaut ----------------------------------------------------------

def test_fest_verbaut_roundtrip_and_cleaning(client):
    dev = _create(client, "UP-Aktor Flur", fest_verbaut="yes")
    assert dev["fest_verbaut"] == "yes"

    r = client.put(f"/api/devices/{dev['uuid']}", json={"fest_verbaut": "no"})
    assert r.json()["fest_verbaut"] == "no"
    # Alles ausser yes/no ist "unbekannt" -- auch eine uebersetzte Beschriftung.
    r = client.put(f"/api/devices/{dev['uuid']}", json={"fest_verbaut": "Ja"})
    assert r.json()["fest_verbaut"] is None
    r = client.put(f"/api/devices/{dev['uuid']}", json={"fest_verbaut": "yes"})
    r = client.put(f"/api/devices/{dev['uuid']}", json={"fest_verbaut": None})
    assert r.json()["fest_verbaut"] is None


def test_fest_verbaut_is_in_history(client):
    dev = _create(client, "Steckdose Kueche")
    client.put(f"/api/devices/{dev['uuid']}", json={"fest_verbaut": "yes"})
    hist = client.get(f"/api/devices/{dev['uuid']}/history").json()
    rows = hist["items"] if isinstance(hist, dict) else hist
    assert [(h["field"], h["new_value"]) for h in rows] == [("fest_verbaut", "yes")]


@pytest.mark.parametrize("typ,power,expected", [
    ("Steckdose", None, "yes"),
    ("Lichtschalter", "230V", "yes"),
    ("Aktor/Relais", "", "yes"),
    ("Rollladen", None, "yes"),
    ("Lichtschalter", "Batterie", None),   # Funktaster mit Knopfzelle
    ("Steckdose", "Akku", None),
    ("Sensor", None, None),
    ("Leuchtmittel", None, None),
    (None, None, None),
])
def test_guess_fest_verbaut(typ, power, expected):
    from app.services.ha_import import guess_fest_verbaut

    assert guess_fest_verbaut(typ, power) == expected


@pytest.mark.parametrize("typ,name,model,expected", [
    # Box-Test 13.12.2026: die 16 Vorbelegungen der echten Anlage (anonymisiert
    # auf Typ/Name/Modell). 7 stimmten, 9 nicht.
    ("Steckdose", "Zwischenstecker kompakt", "PLUG_COMPACT", None),
    ("Steckdose", "Steckdose Eins", "P110", None),
    ("Steckdose", "Stehlampe", "ANTELA Smart Plug (bfbcd577)", None),
    ("Steckdose", "WP Garage", "smart plug (bfc87ac5)", None),
    ("Aktor/Relais", "Anwesenheitssimulation", "PRESENCE_SIMULATION_SERVICE", None),
    ("Aktor/Relais", "Zigbee2MQTT Bridge", "Bridge", None),
    ("Aktor/Relais", "HA-MCP Server", "ha-mcp (in-process server)", None),
    ("Steckdose", "Steckdose Gast 2 Wand",
     "Wall-mounted electrical EU/FR/UK socket with power monitoring and USB", "yes"),
    ("Rollladen", "Rollladen Gast 2", "Curtain/blind switch", "yes"),
    ("Aktor/Relais", "Licht Gast 2", "Smart light switch - 1 gang", "yes"),
    ("Aktor/Relais", "Wallbox", "EVC22-3AC-20", "yes"),
    ("Aktor/Relais", "PV 12,87 kWp", "Shelly Pro 3EM", "yes"),
    # Weitere gaengige Zwischenstecker
    ("Steckdose", "Waschmaschine", "FRITZ!DECT 200", None),
    ("Steckdose", "Trockner", "Shelly Plus Plug S", None),
    ("Steckdose", "Kaffee", "TRADFRI control outlet", None),
    ("Steckdose", "Funkstecker Balkon", None, None),
    ("Aktor/Relais", "Steckdosenleiste Buero", "Power Strip 4", None),
    # Kein Fehlalarm: "Steckdose" allein ist kein Zwischenstecker.
    ("Steckdose", "Steckdose Kueche", "Unterputz-Steckdose", "yes"),
    ("Lichtschalter", "Schalter Flur", "Shelly 1PM", "yes"),
])
def test_guess_fest_verbaut_skips_plugs_and_software(typ, name, model, expected):
    from app.services.ha_import import guess_fest_verbaut

    assert guess_fest_verbaut(typ, None, name, model) == expected


def test_recategorize_helper_looks_at_name_and_model():
    from app.routers.ha_proxy import _classify_fest_verbaut

    plug = {"typ": "Steckdose", "stromversorgung": None, "fest_verbaut": None,
            "bezeichnung": "Stehlampe", "modell": "Smart Plug"}
    assert _classify_fest_verbaut(plug, "Steckdose", None) is None
    assert _classify_fest_verbaut({**plug, "modell": "Wall socket"}, "Steckdose", None) == "yes"


def test_recategorize_helper_only_fills_empty_fields():
    from app.routers.ha_proxy import _classify_fest_verbaut

    leer = {"typ": "Steckdose", "stromversorgung": None, "fest_verbaut": None}
    assert _classify_fest_verbaut(leer, "Steckdose", None) == "yes"
    # Von Hand auf "nein" gesetzt: bleibt.
    assert _classify_fest_verbaut({**leer, "fest_verbaut": "no"}, "Steckdose", None) is None
    # Der neue Typ zaehlt, nicht der alte.
    assert _classify_fest_verbaut({**leer, "typ": "Sonstiges"}, "Lichtschalter", None) == "yes"
    assert _classify_fest_verbaut(leer, "Sensor", None) is None
    # Frisch erkannte Batterie verhindert die Vorbelegung.
    assert _classify_fest_verbaut(leer, "Lichtschalter", "Batterie") is None


def test_ha_import_prefills_fest_verbaut(tmp_path, monkeypatch):
    from app.config import settings
    from app.services import ha_import

    monkeypatch.setattr(settings, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setattr(settings, "PHOTOS_DIR", tmp_path / "photos")
    from app.database import init_db, get_db

    init_db()
    devs = [
        {"id": "plug", "name": "Aktor Bad", "manufacturer": "Shelly", "model": "Shelly 1PM",
         "area_id": None, "config_entries": ["ce1"], "primary_config_entry": "ce1",
         "identifiers": [["shelly", "plug"]], "connections": [], "via_device_id": None,
         "entry_type": None},
        {"id": "temp", "name": "Temperatur Bad", "manufacturer": "Aqara", "model": "T1",
         "area_id": None, "config_entries": ["ce2"], "primary_config_entry": "ce2",
         "identifiers": [["zha", "temp"]], "connections": [], "via_device_id": None,
         "entry_type": None},
    ]
    ents = [
        {"entity_id": "switch.aktor_bad", "device_id": "plug", "config_entry_id": "ce1",
         "platform": "shelly", "original_device_class": "outlet"},
        {"entity_id": "sensor.temperatur_bad", "device_id": "temp", "config_entry_id": "ce2",
         "platform": "zha", "original_device_class": "temperature"},
    ]

    async def _devs():
        return [dict(d) for d in devs]

    async def _ents():
        return [dict(e) for e in ents]

    async def _areas():
        return []

    monkeypatch.setattr(ha_import, "get_ha_device_registry", _devs)
    monkeypatch.setattr(ha_import, "get_ha_entity_registry", _ents)
    monkeypatch.setattr(ha_import, "get_areas", _areas)

    result = asyncio.run(ha_import.import_ha_devices())
    assert result["imported"] == 2
    with get_db() as conn:
        rows = {r["ha_device_id"]: (r["typ"], r["fest_verbaut"]) for r in conn.execute(
            "SELECT ha_device_id, typ, fest_verbaut FROM devices").fetchall()}
    from app.services.ha_import import FEST_VERBAUT_TYPES

    assert rows["plug"][0] in FEST_VERBAUT_TYPES, rows
    assert rows["plug"][1] == "yes"
    assert rows["temp"][0] not in FEST_VERBAUT_TYPES, rows
    assert rows["temp"][1] is None


def test_presets_and_export_carry_fest_verbaut(client):
    from app.routers.export import EXPORT_FIELD_PRESETS

    for preset in ("rueckbau", "notfallmappe"):
        assert "fest_verbaut" in EXPORT_FIELD_PRESETS[preset]
    assert "fest_verbaut" not in EXPORT_FIELD_PRESETS["versicherung"]

    _create(client, "Aktor Flur", fest_verbaut="yes")
    _create(client, "Zwischenstecker", fest_verbaut="no")
    _create(client, "Sensor")
    r = client.get("/api/export/xlsx", params={"fields": "bezeichnung,fest_verbaut"})
    assert r.status_code == 200, r.text
    from openpyxl import load_workbook

    ws = load_workbook(io.BytesIO(r.content)).active
    rows = [[c.value for c in row] for row in ws.iter_rows()]
    header_idx = next(i for i, row in enumerate(rows) if "Fest verbaut" in row)
    col = rows[header_idx].index("Fest verbaut")
    name_col = rows[header_idx].index("Bezeichnung")
    werte = {row[name_col]: row[col] for row in rows[header_idx + 1:] if row[name_col]}
    assert werte["Aktor Flur"] == "Ja"
    assert werte["Zwischenstecker"] == "Nein"
    assert werte["Sensor"] in (None, "")

    r = client.get("/api/export/pdf", params={"fields": ",".join(EXPORT_FIELD_PRESETS["rueckbau"])})
    assert r.status_code == 200 and r.content[:4] == b"%PDF"


def test_excel_import_reads_fest_verbaut(client):
    from app.services.excel_import import parse_xlsx
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.append(["Typ", "Bezeichnung", "Fest verbaut"])
    ws.append(["Steckdose", "Dose 1", "Ja"])
    ws.append(["Steckdose", "Dose 2", "Nein"])
    ws.append(["Steckdose", "Dose 3", None])
    buf = io.BytesIO()
    wb.save(buf)
    parsed = parse_xlsx(buf.getvalue())
    geraete = parsed if isinstance(parsed, list) else parsed.get("devices") or parsed.get("items")
    assert [g.get("fest_verbaut") for g in geraete] == ["yes", "no", None]


def test_pdf_header_wraps_two_word_labels():
    from fpdf import FPDF
    from app.services.pdf_export import _wrap_header

    pdf = FPDF(orientation="L")
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 6)
    assert _wrap_header(pdf, "Fest verbaut", 10.0) == ["Fest", "verbaut"]
    assert _wrap_header(pdf, "Fest verbaut", 30.0) == ["Fest verbaut"]
    assert _wrap_header(pdf, "Typ", 6.0) == ["Typ"]
    # Drei Woerter: der Umbruch, bei dem die laengere Zeile am kuerzesten ist.
    assert _wrap_header(pdf, "Hinweis ohne HA", 13.0) == ["Hinweis", "ohne HA"]


# --- Pflegestand -----------------------------------------------------------

def test_reviewed_and_focus_reach_the_server(client):
    dev = _create(client, "Router")
    assert dev["reviewed"] == 0 and dev["focus"] == 0

    v0 = dev["sync_version"]
    r = client.put(f"/api/devices/{dev['uuid']}", json={"reviewed": 1})
    assert r.status_code == 200
    assert r.json()["reviewed"] == 1
    assert r.json()["sync_version"] == v0 + 1   # andere Browser ziehen nach
    assert _get(client, dev["uuid"])["reviewed"] == 1

    r = client.put(f"/api/devices/{dev['uuid']}", json={"focus": True})
    assert r.json()["focus"] == 1 and r.json()["reviewed"] == 1
    r = client.put(f"/api/devices/{dev['uuid']}", json={"focus": None, "reviewed": 0})
    assert r.json()["focus"] == 0 and r.json()["reviewed"] == 0


def test_pflegestand_is_not_in_history(client):
    dev = _create(client, "Router")
    client.put(f"/api/devices/{dev['uuid']}", json={"reviewed": 1, "focus": 1})
    hist = client.get(f"/api/devices/{dev['uuid']}/history").json()
    rows = hist["items"] if isinstance(hist, dict) else hist
    assert rows == []


def test_create_with_flags(client):
    dev = _create(client, "Schon geprueft", reviewed=1, focus=1)
    assert dev["reviewed"] == 1 and dev["focus"] == 1


def test_list_returns_flags(client):
    a = _create(client, "A")
    _create(client, "B")
    client.put(f"/api/devices/{a['uuid']}", json={"reviewed": 1})
    items = client.get("/api/devices", params={"per_page": 100}).json()["items"]
    assert {i["bezeichnung"]: i["reviewed"] for i in items} == {"A": 1, "B": 0}
    assert all("focus" in i and "fest_verbaut" in i for i in items)


def test_bulk_update_sets_flags_and_fest_verbaut(client):
    a, b, c = (_create(client, n) for n in "ABC")
    r = client.put("/api/devices/bulk/update", json={
        "uuids": [a["uuid"], b["uuid"]],
        "updates": {"reviewed": True, "fest_verbaut": "yes"},
    })
    assert r.status_code == 200 and r.json()["updated"] == 2
    assert _get(client, a["uuid"])["reviewed"] == 1
    assert _get(client, b["uuid"])["fest_verbaut"] == "yes"
    assert _get(client, c["uuid"])["reviewed"] == 0

    r = client.put("/api/devices/bulk/update", json={
        "uuids": [a["uuid"]], "updates": {"fest_verbaut": "", "focus": 1},
    })
    assert _get(client, a["uuid"])["fest_verbaut"] is None
    assert _get(client, a["uuid"])["focus"] == 1


def test_bulk_flags_without_snapshot_or_history(client, tmp_path):
    a, b, c = (_create(client, n) for n in "ABC")
    r = client.put("/api/devices/bulk/flags", json={"uuids": [a["uuid"], b["uuid"]], "reviewed": True})
    assert r.status_code == 200 and r.json()["updated"] == 2
    assert _get(client, a["uuid"])["reviewed"] == 1
    assert _get(client, a["uuid"])["sync_version"] == a["sync_version"] + 1
    assert _get(client, c["uuid"])["reviewed"] == 0

    r = client.put("/api/devices/bulk/flags", json={"uuids": [a["uuid"]], "reviewed": False, "focus": True})
    assert _get(client, a["uuid"])["reviewed"] == 0 and _get(client, a["uuid"])["focus"] == 1

    assert client.put("/api/devices/bulk/flags", json={"uuids": [a["uuid"]]}).status_code == 400
    assert client.put("/api/devices/bulk/flags", json={"uuids": [], "focus": True}).status_code == 400
    hist = client.get(f"/api/devices/{a['uuid']}/history").json()
    assert (hist["items"] if isinstance(hist, dict) else hist) == []


def test_bulk_update_is_put_only(client):
    """Die Sammelbearbeitung der Liste rief den Weg bis 3.1.1 mit POST auf und
    bekam 405 -- die Aenderung stand dann nur im Browser."""
    a = _create(client, "A")
    body = {"uuids": [a["uuid"]], "updates": {"typ": "Sensor"}}
    assert client.post("/api/devices/bulk/update", json=body).status_code == 405
    assert client.put("/api/devices/bulk/update", json=body).status_code == 200
    assert _get(client, a["uuid"])["typ"] == "Sensor"


def test_migration_adds_columns_to_old_database(tmp_path, monkeypatch):
    from app.config import settings

    path = tmp_path / "alt.db"
    con = sqlite3.connect(path)
    con.execute("""CREATE TABLE devices (
        id INTEGER PRIMARY KEY AUTOINCREMENT, uuid TEXT UNIQUE NOT NULL, nr INTEGER,
        typ TEXT NOT NULL, bezeichnung TEXT NOT NULL, modell TEXT, hersteller TEXT,
        standort_area_id TEXT, standort_name TEXT, standort_floor_id TEXT,
        seriennummer TEXT, mac_adresse TEXT, ip_adresse TEXT, firmware TEXT,
        integration TEXT, stromversorgung TEXT, netzwerk TEXT, anschaffungsdatum TEXT,
        garantie_bis TEXT, funktion TEXT, anmerkungen TEXT, ha_entity_id TEXT,
        ha_device_id TEXT, ain_artikelnr TEXT, reviewed INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        updated_at TEXT NOT NULL DEFAULT (datetime('now')), deleted_at TEXT,
        sync_version INTEGER NOT NULL DEFAULT 1)""")
    con.execute("INSERT INTO devices (uuid, typ, bezeichnung, reviewed) VALUES ('u1', 'Steckdose', 'Alt', 1)")
    con.commit()
    con.close()

    monkeypatch.setattr(settings, "DB_PATH", path)
    monkeypatch.setattr(settings, "PHOTOS_DIR", tmp_path / "photos")
    from app.database import init_db, get_db

    init_db()
    init_db()  # zweiter Lauf darf nichts kaputt machen
    with get_db() as conn:
        row = dict(conn.execute("SELECT * FROM devices WHERE uuid = 'u1'").fetchone())
    # Bestehendes Haekchen bleibt, neue Spalten sind da, nichts wird geraten.
    assert row["reviewed"] == 1
    assert row["focus"] == 0
    assert row["fest_verbaut"] is None
