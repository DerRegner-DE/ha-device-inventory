"""v3.2.0 (Roadmap Nr. 32, GitHub #28): Folge-Import mit Vorschau und
Ausschlussliste. Bewusst entfernte HA-Geraete kommen nicht wieder herein,
Sammel-Resets schliessen nichts aus."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def _dev(i: str, name: str) -> dict:
    return {"id": i, "name": name, "manufacturer": "Reolink", "model": "RLC-810A",
            "config_entries": [f"ce{i}"], "primary_config_entry": f"ce{i}",
            "serial_number": None, "connections": []}


DEVICES = [_dev("a", "Cam A"), _dev("b", "Cam B"), _dev("c", "Cam C")]


@pytest.fixture
def db(tmp_path, monkeypatch):
    from app.config import settings
    from app.services import ha_import

    monkeypatch.setattr(settings, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setattr(settings, "PHOTOS_DIR", tmp_path / "photos")
    from app.database import init_db

    init_db()

    async def devs():
        return [dict(d) for d in DEVICES]

    async def ents():
        return [{"entity_id": f"camera.cam_{d['id']}", "device_id": d["id"],
                 "config_entry_id": f"ce{d['id']}", "platform": "reolink"} for d in DEVICES]

    async def areas():
        return []

    monkeypatch.setattr(ha_import, "get_ha_device_registry", devs)
    monkeypatch.setattr(ha_import, "get_ha_entity_registry", ents)
    monkeypatch.setattr(ha_import, "get_areas", areas)


def _run(**kw):
    from app.services.ha_import import import_ha_devices

    return asyncio.run(import_ha_devices(**kw))


def _uuid(ha_id: str) -> str:
    from app.database import get_db

    with get_db() as conn:
        return conn.execute(
            "SELECT uuid FROM devices WHERE ha_device_id = ? ORDER BY id DESC", (ha_id,)
        ).fetchone()["uuid"]


def _active() -> set[str]:
    from app.database import get_db

    with get_db() as conn:
        return {r[0] for r in conn.execute(
            "SELECT ha_device_id FROM devices WHERE deleted_at IS NULL").fetchall()}


def _client():
    from fastapi.testclient import TestClient
    from fastapi import FastAPI
    from app.routers import devices, ha_proxy

    app = FastAPI()
    app.include_router(devices.router, prefix="/api")
    app.include_router(ha_proxy.router, prefix="/api")
    return TestClient(app)


def test_trashed_device_is_not_reimported(db):
    _run()
    assert _active() == {"a", "b", "c"}
    c = _client()
    assert c.delete(f"/api/devices/{_uuid('b')}").status_code == 204

    result = _run()
    assert result["imported"] == 0
    assert result["skipped_excluded"] == 1
    assert _active() == {"a", "c"}


def test_purged_device_stays_excluded_until_lifted(db):
    _run()
    c = _client()
    uuid_b = _uuid("b")
    c.delete(f"/api/devices/{uuid_b}")
    assert c.delete(f"/api/devices/trash/{uuid_b}").status_code == 204

    items = c.get("/api/ha/import-exclusions").json()["items"]
    assert [(i["ha_device_id"], i["reason"]) for i in items] == [("b", "deleted")]
    assert _run()["imported"] == 0

    assert c.post("/api/ha/import-exclusions/lift", json={"ha_device_ids": ["b"]}).json()["lifted"] == 1
    assert _run()["imported"] == 1
    assert _active() == {"a", "b", "c"}


def test_restore_lifts_trash_exclusion(db):
    _run()
    c = _client()
    uuid_b = _uuid("b")
    c.delete(f"/api/devices/{uuid_b}")
    assert c.post(f"/api/devices/{uuid_b}/restore").status_code == 200
    assert c.get("/api/ha/import-exclusions").json()["total"] == 0
    assert _run()["imported"] == 0  # wieder aktiv -> Dublette, nicht neu
    assert _active() == {"a", "b", "c"}


def test_trash_exclusion_cannot_be_lifted_while_in_trash(db):
    _run()
    c = _client()
    c.delete(f"/api/devices/{_uuid('b')}")
    assert c.post("/api/ha/import-exclusions/lift", json={"ha_device_ids": None}).json()["lifted"] == 0
    assert c.get("/api/ha/import-exclusions").json()["total"] == 1


def test_mass_reset_excludes_nothing(db):
    """'Alle Geraete in den Papierkorb' ist ein Neustart, kein Ausschluss."""
    from app.database import get_db

    _run()
    with get_db() as conn:
        conn.execute("UPDATE devices SET deleted_at = datetime('now')")
    assert _run()["imported"] == 3


def test_preview_writes_nothing_and_lists_candidates(db):
    _run(selected_ids=["a"])
    preview = _run(dry_run=True)
    assert preview["dry_run"] is True
    assert sorted(c["ha_device_id"] for c in preview["candidates"]) == ["b", "c"]
    assert preview["skipped_duplicates"] == 1
    assert _active() == {"a"}


def test_selection_with_decline_keeps_unselected_out(db):
    result = _run(selected_ids=["a", "c"], decline_unselected=True)
    assert result["imported"] == 2
    assert result["declined"] == 1
    assert _active() == {"a", "c"}

    from app.database import get_db
    from app.services import import_exclusions

    with get_db() as conn:
        assert [(i["ha_device_id"], i["reason"]) for i in import_exclusions.list_exclusions(conn)] == [("b", "declined")]
    assert _run()["imported"] == 0
    assert _run(dry_run=True)["candidates"] == []


def test_decline_only_what_the_preview_offered(db):
    """Ein Geraet, das erst nach der Vorschau in HA auftaucht (hier "c"),
    wird uebersprungen, aber nicht ausgeschlossen."""
    result = _run(selected_ids=["a"], decline_unselected=True, offered_ids=["a", "b"])
    assert result["imported"] == 1
    assert result["declined"] == 1
    assert result["skipped_unselected"] == 2
    assert [c["ha_device_id"] for c in _run(dry_run=True)["candidates"]] == ["c"]


def test_import_endpoint_passes_offered_ids(db, monkeypatch):
    from app.routers import ha_proxy

    seen = {}

    async def fake_task(selected_ids=None, decline_unselected=False, offered_ids=None):
        seen.update(selected=selected_ids, decline=decline_unselected, offered=offered_ids)

    monkeypatch.setattr(ha_proxy, "_run_import_task", fake_task)
    r = _client().post("/api/ha/import-devices", json={
        "selected_ids": ["a"], "decline_unselected": True, "offered_ids": ["a", "b"]})
    assert r.status_code == 200
    assert seen == {"selected": ["a"], "decline": True, "offered": ["a", "b"]}


def test_selection_without_decline_offers_again(db):
    _run(selected_ids=["a"])
    assert sorted(c["ha_device_id"] for c in _run(dry_run=True)["candidates"]) == ["b", "c"]


def test_migration_takes_over_existing_trash(tmp_path, monkeypatch):
    """Bestand vor 3.2.0: was schon im Papierkorb liegt, wird uebernommen."""
    import sqlite3
    from app.config import settings

    monkeypatch.setattr(settings, "DB_PATH", tmp_path / "old.db")
    monkeypatch.setattr(settings, "PHOTOS_DIR", tmp_path / "photos")
    from app.database import init_db, get_db

    init_db()
    with get_db() as conn:
        conn.execute("DROP TABLE import_exclusions")
        conn.execute("INSERT INTO devices (uuid, typ, bezeichnung, ha_device_id, deleted_at) "
                     "VALUES ('u1', 'Kamera', 'Alt', 'old1', datetime('now'))")
        conn.execute("INSERT INTO devices (uuid, typ, bezeichnung, ha_device_id) "
                     "VALUES ('u2', 'Kamera', 'Aktiv', 'old2')")
    init_db()
    with get_db() as conn:
        rows = conn.execute("SELECT ha_device_id, reason FROM import_exclusions").fetchall()
    assert [tuple(r) for r in rows] == [("old1", "trash")]
    init_db()  # zweiter Start: nichts doppelt, nichts neu
    with get_db() as conn:
        assert conn.execute("SELECT COUNT(*) FROM import_exclusions").fetchone()[0] == 1
