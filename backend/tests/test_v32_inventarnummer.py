"""v3.2.0 (Forum #93): eigene Inventarnummer mit Ausnahme "Sachgesamtheit".

Abgesichert wird:
  - fuehrende Nullen bleiben erhalten (API, Excel hin und zurueck),
  - die Nummer laesst sich nachtraeglich aendern und leeren, die Aenderung
    steht im Verlauf,
  - doppelte Nummern werden erkannt -- ausser wenn ALLE Geraete mit der
    Nummer als Sachgesamtheit markiert sind,
  - Papierkorb-Geraete zaehlen nicht mit,
  - Migration einer Bestandsdatenbank,
  - Suche findet die Nummer.
"""

from __future__ import annotations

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
    from app.routers import devices, import_data, history

    init_db()
    app = FastAPI()
    app.include_router(devices.router, prefix="/api")
    app.include_router(import_data.router, prefix="/api")
    app.include_router(history.router, prefix="/api")
    return TestClient(app)


def _create(client, name, nummer=None, sg=None):
    body = {"typ": "Sonstiges", "bezeichnung": name}
    if nummer is not None:
        body["inventarnummer"] = nummer
    if sg is not None:
        body["sachgesamtheit"] = sg
    r = client.post("/api/devices", json=body)
    assert r.status_code == 201, r.text
    return r.json()


def _check(client, nummer, sg=False, exclude=None):
    params = {"nummer": nummer, "sachgesamtheit": str(sg).lower()}
    if exclude:
        params["exclude"] = exclude
    r = client.get("/api/devices/inventory-check", params=params)
    assert r.status_code == 200, r.text
    return r.json()["conflicts"]


@pytest.mark.parametrize("raw,expected", [
    ("0001", "0001"),
    ("  0042 ", "0042"),
    ("", None),
    ("   ", None),
    (None, None),
    (7.0, "7"),          # Excel-Zahlenzelle
    (5667, "5667"),
    ("A-01", "A-01"),
])
def test_clean(raw, expected):
    from app.services.inventory import clean_inventarnummer
    assert clean_inventarnummer(raw) == expected


def test_leading_zero_and_later_change(client):
    d = _create(client, "IKEA Fernbedienung", " 0001 ")
    assert d["inventarnummer"] == "0001"
    assert d["sachgesamtheit"] is None

    r = client.put(f"/api/devices/{d['uuid']}", json={"inventarnummer": "0002"})
    assert r.status_code == 200 and r.json()["inventarnummer"] == "0002"
    r = client.put(f"/api/devices/{d['uuid']}", json={"inventarnummer": ""})
    assert r.json()["inventarnummer"] is None

    items = client.get(f"/api/devices/{d['uuid']}/history").json()["items"]
    werte = [(e["old_value"], e["new_value"]) for e in items if e["field"] == "inventarnummer"]
    assert ("0001", "0002") in werte and ("0002", None) in werte


def test_duplicate_detected(client):
    a = _create(client, "Fernbedienung Wohnzimmer", "0001")
    assert _check(client, "0001") and _check(client, "0001")[0]["uuid"] == a["uuid"]
    # Gross-/Kleinschreibung und Rand-Leerzeichen zaehlen nicht
    _create(client, "Router", "A-01")
    assert len(_check(client, " a-01 ")) == 1
    # eigenes Geraet ist kein Konflikt
    assert _check(client, "0001", exclude=a["uuid"]) == []
    # freie Nummer
    assert _check(client, "0003") == []
    assert _check(client, "") == []


def test_sachgesamtheit_exception(client):
    a = _create(client, "PC Gehaeuse", "0100", sg="yes")
    # neues Geraet mit Sachgesamtheit: erlaubt
    assert _check(client, "0100", sg=True) == []
    # neues Geraet OHNE Sachgesamtheit: Konflikt
    assert len(_check(client, "0100", sg=False)) == 1
    # ein Mitglied ohne Haken -> dann kollidiert auch ein neues Mitglied mit Haken
    b = _create(client, "Monitor", "0100", sg="no")
    conflicts = _check(client, "0100", sg=True)
    assert [c["uuid"] for c in conflicts] == [b["uuid"]]
    # Gruppenuebersicht meldet die Nummer
    groups = client.get("/api/devices/inventory-conflicts").json()["groups"]
    assert len(groups) == 1 and groups[0]["inventarnummer"] == "0100"
    # Haken nachtraeglich setzen -> Gruppe in Ordnung
    client.put(f"/api/devices/{b['uuid']}", json={"sachgesamtheit": "yes"})
    assert client.get("/api/devices/inventory-conflicts").json()["groups"] == []
    assert _check(client, "0100", sg=True, exclude=a["uuid"]) == []


def test_trash_does_not_count(client):
    a = _create(client, "Alt", "0007")
    client.delete(f"/api/devices/{a['uuid']}")
    assert _check(client, "0007") == []


def test_search_finds_number(client):
    _create(client, "Fernbedienung", "5667")
    _create(client, "Anderes", "0001")
    items = client.get("/api/devices", params={"q": "5667"}).json()["items"]
    assert [i["bezeichnung"] for i in items] == ["Fernbedienung"]


def test_excel_roundtrip_keeps_zeros(client):
    from app.services.excel_export import export_devices_to_xlsx
    from app.services.excel_import import parse_xlsx

    devs = [
        {"id": 1, "typ": "Sonstiges", "bezeichnung": "A", "inventarnummer": "0001", "sachgesamtheit": "yes"},
        {"id": 2, "typ": "Sonstiges", "bezeichnung": "B", "inventarnummer": "0001", "sachgesamtheit": "yes"},
        {"id": 3, "typ": "Sonstiges", "bezeichnung": "C"},
    ]
    data = export_devices_to_xlsx(devs, fields=["nr", "typ", "bezeichnung", "inventarnummer", "sachgesamtheit"], flat=True)

    from openpyxl import load_workbook
    import io
    ws = load_workbook(io.BytesIO(data)).active
    assert ws.cell(row=1, column=4).value == "Inventarnummer"
    assert ws.cell(row=2, column=4).value == "0001"
    assert ws.cell(row=2, column=4).number_format == "@"

    parsed = parse_xlsx(data)
    by = {d["bezeichnung"]: d for d in parsed}
    assert by["A"]["inventarnummer"] == "0001"
    assert by["A"]["sachgesamtheit"] == "yes"
    assert by["C"]["inventarnummer"] is None

    xlsx = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    r = client.post("/api/import/xlsx", files={"file": ("e.xlsx", data, xlsx)})
    assert r.json()["imported"] == 3
    assert r.json()["inventory_conflicts"] == []


def test_excel_import_reports_conflicts(client):
    from app.services.excel_export import export_devices_to_xlsx

    devs = [
        {"id": 1, "typ": "Sonstiges", "bezeichnung": "A", "inventarnummer": "0009"},
        {"id": 2, "typ": "Sonstiges", "bezeichnung": "B", "inventarnummer": "0009"},
    ]
    data = export_devices_to_xlsx(devs, fields=["typ", "bezeichnung", "inventarnummer"], flat=True)
    xlsx = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    r = client.post("/api/import/xlsx", files={"file": ("e.xlsx", data, xlsx)}).json()
    assert r["imported"] == 2                       # nichts verworfen
    assert r["inventory_conflicts"][0]["inventarnummer"] == "0009"


def test_excel_numeric_cell(tmp_path):
    """Eine von Hand als Zahl eingetragene Zelle kommt als "1", nicht "1.0"."""
    from openpyxl import Workbook
    import io
    from app.services.excel_import import parse_xlsx

    wb = Workbook()
    ws = wb.active
    ws.append(["Typ", "Bezeichnung", "Inventarnummer"])
    ws.append(["Sonstiges", "X", 1])
    buf = io.BytesIO()
    wb.save(buf)
    assert parse_xlsx(buf.getvalue())[0]["inventarnummer"] == "1"


def test_pdf_labels_and_yes_no():
    from app.services import pdf_export
    assert "inventarnummer" in pdf_export.FIELD_LABELS_DE
    assert "sachgesamtheit" in pdf_export.YES_NO_FIELDS


def test_migration_adds_columns(tmp_path, monkeypatch):
    from app.config import settings

    db_path = tmp_path / "old.db"
    monkeypatch.setattr(settings, "DB_PATH", db_path)
    monkeypatch.setattr(settings, "PHOTOS_DIR", tmp_path / "photos")
    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE devices (id INTEGER PRIMARY KEY AUTOINCREMENT, uuid TEXT UNIQUE NOT NULL, "
        "typ TEXT NOT NULL, bezeichnung TEXT NOT NULL, "
        "created_at TEXT NOT NULL DEFAULT (datetime('now')), "
        "updated_at TEXT NOT NULL DEFAULT (datetime('now')), "
        "sync_version INTEGER NOT NULL DEFAULT 1)"
    )
    conn.execute("INSERT INTO devices (uuid, typ, bezeichnung) VALUES ('old-1', 'Sensor', 'Alt')")
    conn.commit()
    conn.close()

    from app.database import init_db, get_db
    init_db()
    with get_db() as c:
        cols = {row[1] for row in c.execute("PRAGMA table_info(devices)").fetchall()}
        assert {"inventarnummer", "sachgesamtheit"} <= cols
        row = c.execute("SELECT * FROM devices WHERE uuid = 'old-1'").fetchone()
        assert row["inventarnummer"] is None and row["bezeichnung"] == "Alt"


def test_merge_and_history_and_ha_protection_lists():
    from app.services.merge import FILLABLE_FIELDS
    from app.services.history import TRACKED_FIELDS
    from app.routers.ha_proxy import HANDGEPFLEGTE_FELDER
    assert "inventarnummer" in FILLABLE_FIELDS
    assert "inventarnummer" in TRACKED_FIELDS and "sachgesamtheit" in TRACKED_FIELDS
    assert "inventarnummer" in HANDGEPFLEGTE_FELDER


def test_export_sort_by_inventarnummer():
    from app.routers.export import inventarnummer_sort_key
    rows = [
        {"bezeichnung": "ohne"},
        {"bezeichnung": "b", "inventarnummer": "0010"},
        {"bezeichnung": "c", "inventarnummer": "A-01"},
        {"bezeichnung": "a", "inventarnummer": "0002"},
        {"bezeichnung": "d", "inventarnummer": "5667"},
        {"bezeichnung": "e", "inventarnummer": "a-2"},
        {"bezeichnung": "f", "inventarnummer": "A-10"},
    ]
    rows.sort(key=inventarnummer_sort_key)
    assert [r["bezeichnung"] for r in rows] == ["a", "b", "d", "c", "e", "f", "ohne"]


def test_export_endpoint_sort_inventarnummer(tmp_path, monkeypatch):
    from app.config import settings
    monkeypatch.setattr(settings, "DB_PATH", tmp_path / "t.db")
    monkeypatch.setattr(settings, "PHOTOS_DIR", tmp_path / "photos")
    from fastapi import FastAPI
    from app.database import init_db
    from app.routers import devices, export
    import io
    from openpyxl import load_workbook

    init_db()
    app = FastAPI()
    app.include_router(devices.router, prefix="/api")
    app.include_router(export.router, prefix="/api")
    c = TestClient(app)
    for name, nr in [("Z", "0010"), ("Y", None), ("X", "0002")]:
        body = {"typ": "Sonstiges", "bezeichnung": name}
        if nr:
            body["inventarnummer"] = nr
        c.post("/api/devices", json=body)
    r = c.get("/api/export/xlsx", params={"fields": "inventarnummer,bezeichnung", "sort": "inventarnummer"})
    assert r.status_code == 200
    ws = load_workbook(io.BytesIO(r.content)).active
    assert [ws.cell(row=i, column=2).value for i in (2, 3, 4)] == ["X", "Z", "Y"]


@pytest.mark.parametrize("nummer", ["ABC", "INV-0001-X", "PC-Büro-01", "a-b-c", "0001-A"])
def test_letters_and_hyphen_allowed(client, nummer):
    d = _create(client, f"Geraet {nummer}", nummer)
    assert d["inventarnummer"] == nummer
    assert len(_check(client, nummer)) == 1
    items = client.get("/api/devices", params={"q": nummer}).json()["items"]
    assert [i["uuid"] for i in items] == [d["uuid"]]


# --- v3.2.1 (Forum #93): naechste freie Nummer -----------------------------

@pytest.mark.parametrize("numbers, current, expected", [
    ([], "", "0001"),
    (["0001", "0002", "0003", "5667"], "", "5668"),
    (["0041"], "", "0042"),
    (["0009", "0010"], "", "0011"),
    (["9999"], "", "10000"),
    (["1", "2", "10"], "", "11"),
    (["0041", "42"], "", "0043"),
    (["EDV-2024-00017"], "", "EDV-2024-00018"),
    (["0001", "EDV-01", "EDV-02"], "", "EDV-03"),
    (["0001", "EDV-01", "EDV-02"], "0007", "0002"),
    (["0001", "edv-01"], "EDV-", "edv-02"),
    (["0001"], "PC-", "PC-0001"),
    (["Keller", " 0004 "], "", "0005"),
])
def test_next_number(numbers, current, expected):
    from app.services.inventory import next_number

    assert next_number(numbers, current) == expected


def _next(client, **params):
    r = client.get("/api/devices/inventory-next", params=params)
    assert r.status_code == 200, r.text
    return r.json()["nummer"]


def test_next_number_endpoint_counts_trash_and_skips_own_device(client):
    assert _next(client) == "0001"
    _create(client, "A", "0001")
    b = _create(client, "B", "0002")
    assert _next(client) == "0003"
    # Das bearbeitete Geraet selbst zaehlt nicht: seine Nummer bleibt.
    assert _next(client, current="0002", exclude=b["uuid"]) == "0002"
    # Papierkorb zaehlt mit: die Nummer klebt evtl. noch am Geraet.
    assert client.delete(f"/api/devices/{b['uuid']}").status_code in (200, 204)
    assert _next(client) == "0003"
