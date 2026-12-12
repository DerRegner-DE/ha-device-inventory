"""v3.2.0: Im Formular geleerte Felder erreichen den Server.

Vorher schickte das Formular geleerte Felder als ``undefined``; sie fielen
beim Versand weg und der Server behielt den alten Wert (lokal leer, im
Export und in HA weiter alt). Jetzt kommt ``null`` an und leert das Feld.
"""

from __future__ import annotations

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
    from app.routers import devices, history

    init_db()
    app = FastAPI()
    app.include_router(devices.router, prefix="/api")
    app.include_router(history.router, prefix="/api")
    return TestClient(app)


FELDER = {
    "seriennummer": "SN-123",
    "modell": "Plug S",
    "anmerkungen": "hinter dem Schrank",
    "external_url": "https://paperless.local/d/1",
    "ohne_ha": "yes",
    "standort_name": "Flur",
}


def test_null_clears_fields_and_logs_history(client):
    d = client.post("/api/devices", json={"typ": "Steckdose", "bezeichnung": "Shelly", **FELDER}).json()
    for f, v in FELDER.items():
        assert d[f] == v

    r = client.put(f"/api/devices/{d['uuid']}", json={f: None for f in FELDER})
    assert r.status_code == 200, r.text
    body = r.json()
    for f in FELDER:
        assert body[f] is None, f

    # Server-Stand (Grundlage fuer Export/MQTT) ist wirklich leer
    fresh = client.get(f"/api/devices/{d['uuid']}").json()
    assert all(fresh[f] is None for f in FELDER)

    items = client.get(f"/api/devices/{d['uuid']}/history").json()["items"]
    geleert = {e["field"] for e in items if e["new_value"] is None}
    assert set(FELDER) <= geleert


def test_untouched_fields_stay(client):
    d = client.post("/api/devices", json={"typ": "Sensor", "bezeichnung": "Bad", "seriennummer": "X1", "modell": "M"}).json()
    client.put(f"/api/devices/{d['uuid']}", json={"modell": None})
    fresh = client.get(f"/api/devices/{d['uuid']}").json()
    assert fresh["modell"] is None and fresh["seriennummer"] == "X1"


def test_null_on_required_fields_is_ignored(client):
    d = client.post("/api/devices", json={"typ": "Sensor", "bezeichnung": "Bad"}).json()
    r = client.put(f"/api/devices/{d['uuid']}", json={"typ": None, "bezeichnung": "", "modell": "Neu"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["typ"] == "Sensor" and body["bezeichnung"] == "Bad" and body["modell"] == "Neu"
