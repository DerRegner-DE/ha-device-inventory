"""Device CRUD endpoints."""

from __future__ import annotations

import math
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query
from pydantic import BaseModel

from app.config import settings
from app.database import get_db, dict_from_row, dicts_from_rows
from app.models import Device, DeviceCreate, DeviceUpdate, DeviceListResponse, Photo, BulkUpdateBody, BulkDeleteBody, BulkRestoreBody
from app.services.mqtt_discovery import publish_device, remove_device as mqtt_remove_device
from app.services.snapshots import create_snapshot
from app.services.history import log_changes
from app.services.merge import find_duplicates, merge_devices
from app.services import import_exclusions
from app.services import inventory
from app.routers.documents import normalize_link_url

router = APIRouter(prefix="/devices", tags=["devices"])

SORTABLE_FIELDS = {
    "nr", "typ", "bezeichnung", "modell", "hersteller", "standort_name",
    "integration", "netzwerk", "created_at", "updated_at",
    "inventarnummer",  # v3.2.0 (Forum #93)
}


def _build_device_response(device_row: dict, conn) -> dict:
    """Attach photos to a device dict."""
    photos = dicts_from_rows(
        conn.execute(
            "SELECT * FROM photos WHERE device_id = ? AND deleted_at IS NULL ORDER BY is_primary DESC, created_at",
            (device_row["id"],)
        ).fetchall()
    )
    device_row["photos"] = photos
    return device_row


@router.get("", response_model=DeviceListResponse)
def list_devices(
    q: str | None = Query(None, description="Search query (bezeichnung, modell, hersteller, funktion)"),
    typ: str | None = Query(None, description="Filter by typ"),
    standort: str | None = Query(None, description="Filter by standort_area_id or standort_name"),
    floor: str | None = Query(None, description="Filter by standort_floor_id"),
    integration: str | None = Query(None, description="Filter by integration"),
    netzwerk: str | None = Query(None, description="Filter by netzwerk"),
    parents_only: bool = Query(False, description="v2.5.0: only return top-level devices (parent_uuid IS NULL)"),
    sort: str = Query("nr", description="Sort field"),
    order: str = Query("asc", description="Sort order: asc or desc"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(50, ge=1, le=10000, description="Items per page"),
):
    where_clauses = ["deleted_at IS NULL"]
    params: list[Any] = []

    if parents_only:
        where_clauses.append("parent_uuid IS NULL")

    if q:
        where_clauses.append(
            "(bezeichnung LIKE ? OR modell LIKE ? OR hersteller LIKE ? OR funktion LIKE ? OR anmerkungen LIKE ?"
            " OR inventarnummer LIKE ?)"
        )
        like = f"%{q}%"
        params.extend([like, like, like, like, like, like])

    if typ:
        where_clauses.append("typ = ?")
        params.append(typ)

    if standort:
        where_clauses.append("(standort_area_id = ? OR standort_name LIKE ?)")
        params.extend([standort, f"%{standort}%"])

    if floor:
        where_clauses.append("standort_floor_id = ?")
        params.append(floor)

    if integration:
        where_clauses.append("integration LIKE ?")
        params.append(f"%{integration}%")

    if netzwerk:
        where_clauses.append("netzwerk LIKE ?")
        params.append(f"%{netzwerk}%")

    where_sql = " AND ".join(where_clauses)

    # Validate sort field
    sort_field = sort if sort in SORTABLE_FIELDS else "nr"
    sort_order = "DESC" if order.lower() == "desc" else "ASC"

    with get_db() as conn:
        # Count
        count_row = conn.execute(f"SELECT COUNT(*) as cnt FROM devices WHERE {where_sql}", params).fetchone()
        total = count_row["cnt"]

        # Paginated query
        offset = (page - 1) * per_page
        rows = dicts_from_rows(
            conn.execute(
                f"SELECT * FROM devices WHERE {where_sql} ORDER BY {sort_field} {sort_order} LIMIT ? OFFSET ?",
                params + [per_page, offset],
            ).fetchall()
        )

        items = [_build_device_response(r, conn) for r in rows]

    return DeviceListResponse(
        items=items,
        total=total,
        page=page,
        per_page=per_page,
        pages=math.ceil(total / per_page) if total > 0 else 1,
    )


# v3.2.0 (Forum #93): Inventarnummer pruefen. Steht vor ``/{uuid}``, sonst
# faengt die Geraete-Route den Pfad ab.
@router.get("/inventory-check")
def inventory_check(
    nummer: str = Query("", description="Inventarnummer, die gespeichert werden soll"),
    sachgesamtheit: bool = Query(False, description="Geraet ist als Sachgesamtheit markiert"),
    exclude: str | None = Query(None, description="UUID des bearbeiteten Geraets"),
):
    with get_db() as conn:
        return {"conflicts": inventory.find_conflicts(conn, nummer, sachgesamtheit, exclude)}


@router.get("/inventory-next")
def inventory_next(
    current: str = Query("", description="Inhalt des Feldes; bestimmt die Nummernserie"),
    exclude: str | None = Query(None, description="UUID des bearbeiteten Geraets"),
):
    """v3.2.1 (Forum #93): naechste freie Inventarnummer vorschlagen."""
    with get_db() as conn:
        return {"nummer": inventory.suggest_next(conn, current, exclude)}


@router.get("/inventory-conflicts")
def inventory_conflicts():
    """Alle Nummern, die gegen die Regel mehrfach vergeben sind."""
    with get_db() as conn:
        return {"groups": inventory.all_conflicts(conn)}


@router.get("/{uuid}", response_model=Device)
def get_device(uuid: str):
    with get_db() as conn:
        row = dict_from_row(
            conn.execute("SELECT * FROM devices WHERE uuid = ? AND deleted_at IS NULL", (uuid,)).fetchone()
        )
        if not row:
            raise HTTPException(status_code=404, detail="Device not found")
        return _build_device_response(row, conn)


TRI_STATE_FIELDS = ("ohne_ha", "schalter_gebrueckt", "sachgesamtheit", "fest_verbaut")
# v3.2.0 (Roadmap Nr. 9): Pflegestand-Marker, als 0/1 gespeichert (NOT NULL).
FLAG_FIELDS = ("reviewed", "focus")


def _clean_flag(value: Any) -> int:
    """0/1 aus allem, was ein Client schickt (true, "1", 1, null ...)."""
    if isinstance(value, str):
        return 1 if value.strip().lower() in ("1", "true", "yes", "ja") else 0
    return 1 if value else 0


def _clean_ohne_ha(value: Any) -> str | None:
    """v3.0.0: ``ohne_ha`` is a tri-state stored language-neutrally.

    Only ``yes``/``no`` are persisted; anything else (empty string from a
    cleared select, a stray label) becomes NULL = "unbekannt", so the export
    never prints a value the user did not choose.
    """
    v = str(value or "").strip().lower()
    return v if v in ("yes", "no") else None


@router.post("", response_model=Device, status_code=201)
def create_device(body: DeviceCreate, background_tasks: BackgroundTasks):
    device_uuid = body.uuid or uuid4().hex

    fields = {
        "uuid": device_uuid,
        "typ": body.typ,
        "bezeichnung": body.bezeichnung,
    }

    # Add optional fields if provided
    optional = [
        "nr", "modell", "hersteller", "standort_area_id", "standort_name",
        "standort_floor_id", "seriennummer", "mac_adresse", "ip_adresse",
        "firmware", "integration", "stromversorgung", "netzwerk",
        "anschaffungsdatum", "garantie_bis", "funktion", "anmerkungen",
        "ha_entity_id", "ha_device_id", "ain_artikelnr",
        "parent_uuid",  # v2.5.0: parent-child grouping
        # v3.0.0: Uebergabe-Doku
        "external_url", "ohne_ha", "ohne_ha_hinweis",
        # v3.1.0: Wandschalter gebrueckt
        "schalter_gebrueckt", "schalter_gebrueckt_hinweis",
        # v3.2.0 (Forum #93): eigene Inventarnummer + Sachgesamtheit
        "inventarnummer", "sachgesamtheit",
        # v3.2.0 (Roadmap Nr. 26 / Nr. 9)
        "fest_verbaut", "reviewed", "focus",
    ]
    for f in optional:
        val = getattr(body, f, None)
        if val is not None:
            fields[f] = val

    # v3.0.0: Gleiche Normalisierung wie bei Dokument-Links (v2.6.5). Ein
    # bloßer Host wie "paperless.local" wird im Ingress-iframe sonst relativ
    # aufgeloest und laeuft auf 401.
    if fields.get("external_url"):
        fields["external_url"] = normalize_link_url(str(fields["external_url"]))
    for tri in TRI_STATE_FIELDS:
        if fields.get(tri) is not None:
            fields[tri] = _clean_ohne_ha(fields[tri])
    for flag in FLAG_FIELDS:
        if flag in fields:
            fields[flag] = _clean_flag(fields[flag])
    if "inventarnummer" in fields:
        fields["inventarnummer"] = inventory.clean_inventarnummer(fields["inventarnummer"])

    columns = ", ".join(fields.keys())
    placeholders = ", ".join(["?"] * len(fields))
    values = list(fields.values())

    with get_db() as conn:
        conn.execute(f"INSERT INTO devices ({columns}) VALUES ({placeholders})", values)
        row = dict_from_row(
            conn.execute("SELECT * FROM devices WHERE uuid = ?", (device_uuid,)).fetchone()
        )
        result = _build_device_response(row, conn)

    # Publish to HA via MQTT discovery (non-blocking).
    # FastAPI's BackgroundTasks accepts the async function reference
    # directly — passing the *called* coroutine instead would never get
    # awaited (RuntimeWarning, MQTT side-effect silently skipped).
    background_tasks.add_task(publish_device, result)
    return result


@router.put("/{uuid}", response_model=Device)
def update_device(uuid: str, body: DeviceUpdate, background_tasks: BackgroundTasks):
    update_data = body.model_dump(exclude_unset=True)
    # v3.2.0: null leert ein Feld (das Formular schickt geleerte Felder so).
    # Typ und Bezeichnung sind Pflicht (NOT NULL) -- ein null dort ignorieren
    # statt mit 500 an der Datenbank zu scheitern.
    for pflicht in ("typ", "bezeichnung"):
        if pflicht in update_data and not (update_data[pflicht] or "").strip():
            del update_data[pflicht]
    if not update_data:
        # Empty payloads happen when the sync queue contains items whose
        # deltas were already applied (or the client saved without changing
        # anything). Return the current row instead of 400 so the queue
        # entry clears — a 400 kept the item stuck forever and every sync
        # tick hammered the endpoint. No write, no sync_version bump.
        with get_db() as conn:
            row = dict_from_row(
                conn.execute(
                    "SELECT * FROM devices WHERE uuid = ? AND deleted_at IS NULL",
                    (uuid,),
                ).fetchone()
            )
            if not row:
                raise HTTPException(status_code=404, detail="Device not found")
            return _build_device_response(row, conn)

    # v3.0.0: siehe create_device — Link absolut machen, Tri-State saeubern.
    if update_data.get("external_url"):
        update_data["external_url"] = normalize_link_url(str(update_data["external_url"]))
    for tri in TRI_STATE_FIELDS:
        if tri in update_data:
            update_data[tri] = _clean_ohne_ha(update_data[tri])
    for flag in FLAG_FIELDS:
        if flag in update_data:
            update_data[flag] = _clean_flag(update_data[flag])
    if "inventarnummer" in update_data:
        update_data["inventarnummer"] = inventory.clean_inventarnummer(update_data["inventarnummer"])

    sets = []
    params: list[Any] = []
    for k, v in update_data.items():
        sets.append(f"{k} = ?")
        params.append(v)

    sets.append("updated_at = datetime('now')")
    sets.append("sync_version = sync_version + 1")
    params.append(uuid)

    with get_db() as conn:
        # v2.5.0: snapshot the pre-edit row for the history log.
        old_row = dict_from_row(
            conn.execute("SELECT * FROM devices WHERE uuid = ? AND deleted_at IS NULL", (uuid,)).fetchone()
        )
        if not old_row:
            raise HTTPException(status_code=404, detail="Device not found")

        cursor = conn.execute(
            f"UPDATE devices SET {', '.join(sets)} WHERE uuid = ? AND deleted_at IS NULL",
            params,
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Device not found")

        # v2.5.0: per-field audit trail for the edit.
        log_changes(conn, uuid, old_row, update_data, source="user")

        row = dict_from_row(
            conn.execute("SELECT * FROM devices WHERE uuid = ?", (uuid,)).fetchone()
        )
        result = _build_device_response(row, conn)

    # Re-publish to HA via MQTT discovery (non-blocking).
    # See note at create_device — pass the function, not the called coro.
    background_tasks.add_task(publish_device, result)
    return result


@router.delete("/{uuid}", status_code=204)
def delete_device(uuid: str, background_tasks: BackgroundTasks):
    with get_db() as conn:
        cursor = conn.execute(
            "UPDATE devices SET deleted_at = datetime('now'), sync_version = sync_version + 1 "
            "WHERE uuid = ? AND deleted_at IS NULL",
            (uuid,),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Device not found")
        # v3.2.0 (GitHub #28): bewusst geloescht -> nicht wieder importieren.
        import_exclusions.exclude_devices(conn, [uuid])

        # Soft-delete associated photos
        conn.execute(
            "UPDATE photos SET deleted_at = datetime('now') "
            "WHERE device_id = (SELECT id FROM devices WHERE uuid = ?)",
            (uuid,),
        )

    # Remove from HA via MQTT discovery (non-blocking).
    # See note at create_device — pass the function, not the called coro,
    # otherwise the cleanup never runs (RuntimeWarning + dangling MQTT topic).
    background_tasks.add_task(mqtt_remove_device, uuid)


@router.get("/{uuid}/children")
def list_children(uuid: str):
    """List devices whose ``parent_uuid`` points at this device.

    Used by the frontend to render grouped Shelly-style sub-devices under
    the parent row. Returns lightweight rows (no photos) — frontend can
    fetch full detail per child on demand.
    """
    with get_db() as conn:
        rows = dicts_from_rows(conn.execute(
            "SELECT uuid, typ, bezeichnung, modell, hersteller, ha_device_id, ha_entity_id "
            "FROM devices WHERE parent_uuid = ? AND deleted_at IS NULL "
            "ORDER BY bezeichnung",
            (uuid,),
        ).fetchall())
    return {"children": rows, "total": len(rows)}


@router.get("/trash/list")
def list_trash():
    """List soft-deleted devices, newest-deletion first.

    Mirrors the main list but *only* returns rows with ``deleted_at IS NOT NULL``.
    Used by the frontend "Papierkorb" view so users can restore devices they
    didn't mean to delete (or undo a bulk-delete that was too wide).
    """
    with get_db() as conn:
        rows = dicts_from_rows(conn.execute(
            "SELECT uuid, typ, bezeichnung, modell, hersteller, standort_name, "
            "integration, netzwerk, deleted_at, updated_at "
            "FROM devices WHERE deleted_at IS NOT NULL "
            "ORDER BY deleted_at DESC"
        ).fetchall())
    return {"items": rows, "total": len(rows)}


# NOTE: "/bulk/restore" MUST be registered before "/{uuid}/restore" —
# FastAPI matches routes in registration order, and the latter (path
# parameter version) would otherwise swallow "/bulk/restore" with
# uuid="bulk" and return 404 ("Device not found"). v2.5.3 bugfix.
@router.post("/bulk/restore")
def bulk_restore_devices(body: BulkRestoreBody):
    """Restore multiple soft-deleted devices at once."""
    if not body.uuids:
        raise HTTPException(status_code=400, detail="No UUIDs provided")
    placeholders = ", ".join(["?"] * len(body.uuids))
    with get_db() as conn:
        cursor = conn.execute(
            f"UPDATE devices SET deleted_at = NULL, sync_version = sync_version + 1, "
            f"updated_at = datetime('now') WHERE uuid IN ({placeholders}) "
            f"AND deleted_at IS NOT NULL",
            body.uuids,
        )
        import_exclusions.release_restored(conn, body.uuids)
        # Restore the photos of every restored device.
        conn.execute(
            f"UPDATE photos SET deleted_at = NULL WHERE device_id IN "
            f"(SELECT id FROM devices WHERE uuid IN ({placeholders})) "
            f"AND deleted_at IS NOT NULL",
            body.uuids,
        )
    return {"restored": cursor.rowcount, "total": len(body.uuids)}


@router.post("/{uuid}/restore")
def restore_device(uuid: str):
    """Un-delete a single device. Also restores its photos that were
    soft-deleted at the same time."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, deleted_at FROM devices WHERE uuid = ?", (uuid,)
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Device not found")
        if row["deleted_at"] is None:
            raise HTTPException(status_code=400, detail="Device is not deleted")

        cursor = conn.execute(
            "UPDATE devices SET deleted_at = NULL, sync_version = sync_version + 1, "
            "updated_at = datetime('now') WHERE uuid = ?",
            (uuid,),
        )
        import_exclusions.release_restored(conn, [uuid])
        # Restore photos that were soft-deleted around the same time.
        # Matching on device_id is enough — photos can only be deleted via
        # their device, so any deleted photo of this device belongs to it.
        conn.execute(
            "UPDATE photos SET deleted_at = NULL WHERE device_id = ? "
            "AND deleted_at IS NOT NULL",
            (row["id"],),
        )
    return {"status": "ok", "restored": cursor.rowcount}


def _purge_devices(conn, ids: list[int]) -> list:
    """Endgueltiges Loeschen aus dem Papierkorb, fuer Einzel- und Sammel-Loeschen.

    Kind-Zeilen zuerst: photos, documents und attachments haben kein
    ``ON DELETE CASCADE``. v3.1.0: Das Einzel-Loeschen raeumte bisher nur
    photos weg und scheiterte bei Geraeten mit Einbauort-Bildern oder
    Dokumenten; ausserdem blieben die Dateien liegen. Gibt die Dateien
    zurueck, die nach dem Commit entfernt werden.
    """
    ph = ", ".join(["?"] * len(ids))
    files = []
    for r in conn.execute(f"SELECT uuid, filename FROM photos WHERE device_id IN ({ph})", ids).fetchall():
        files += [settings.PHOTOS_DIR / r["filename"], settings.PHOTOS_DIR / "thumbs" / f"{r['uuid']}.jpg"]
    for r in conn.execute(f"SELECT filename FROM attachments WHERE device_id IN ({ph})", ids).fetchall():
        files.append(settings.PHOTOS_DIR / r["filename"])
    docs_dir = settings.PHOTOS_DIR.parent / "documents"
    for r in conn.execute(
        f"SELECT uuid FROM documents WHERE device_id IN ({ph}) AND (url IS NULL OR url = '')", ids
    ).fetchall():
        files += list(docs_dir.glob(f"{r['uuid']}*"))
    uuids = [r["uuid"] for r in conn.execute(f"SELECT uuid FROM devices WHERE id IN ({ph})", ids).fetchall()]
    for table in ("photos", "documents", "attachments"):
        conn.execute(f"DELETE FROM {table} WHERE device_id IN ({ph})", ids)
    if uuids:
        # v3.2.0 (GitHub #28): Ausschluss bleibt nach dem endgueltigen Loeschen.
        import_exclusions.mark_purged(conn, uuids)
        uph = ", ".join(["?"] * len(uuids))
        conn.execute(f"DELETE FROM device_aliases WHERE device_uuid IN ({uph})", uuids)
    conn.execute(f"DELETE FROM devices WHERE id IN ({ph})", ids)
    return files


TRASH_RETENTION_DAYS = 30


def purge_expired_trash(days: int = TRASH_RETENTION_DAYS) -> int:
    """v3.1.0: Was laenger als ``days`` Tage im Papierkorb liegt, wird endgueltig
    geloescht -- so, wie App und Handbuch es seit 2.4 ankuendigen. Vorher ein
    Schnappschuss, damit auch das zuruecknehmbar bleibt."""
    with get_db() as conn:
        ids = [r["id"] for r in conn.execute(
            "SELECT id FROM devices WHERE deleted_at IS NOT NULL "
            "AND deleted_at < datetime('now', ?)", (f"-{int(days)} days",),
        ).fetchall()]
    if not ids:
        return 0
    create_snapshot("trash_expired")
    with get_db() as conn:
        files = _purge_devices(conn, ids)
    _remove_files(files)
    return len(ids)


def _remove_files(files: list) -> None:
    for f in files:
        try:
            f.unlink(missing_ok=True)
        except OSError:
            pass  # Datei ist Beiwerk; die Datenbank ist bereits bereinigt


@router.delete("/trash/{uuid}", status_code=204)
def hard_delete_device(uuid: str):
    """Permanently delete a soft-deleted device (empty trash for one item).

    Only works on already-deleted devices — calling this on a live device
    returns 400. Removes photos, documents, attachments and their files.
    """
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, deleted_at FROM devices WHERE uuid = ?", (uuid,)
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Device not found")
        if row["deleted_at"] is None:
            raise HTTPException(
                status_code=400,
                detail="Device is not in trash. Soft-delete it first via DELETE /devices/{uuid}.",
            )
        files = _purge_devices(conn, [row["id"]])
    _remove_files(files)


@router.post("/trash/purge")
def bulk_purge_trash(body: BulkDeleteBody):
    """Permanently delete several already-trashed devices in one call.

    Used by the Papierkorb view's "endgültig löschen" bulk action — selecting
    everything and purging is how a user empties the whole trash. Only rows
    that are actually in the trash (``deleted_at IS NOT NULL``) are removed;
    live devices in the list are ignored, so a stale UUID can never wipe an
    active device.

    Child rows must go before the device rows: the foreign keys on photos,
    documents and attachments have no ``ON DELETE CASCADE``, so deleting the
    device first would fail with ``foreign_keys=ON``.
    """
    if not body.uuids:
        raise HTTPException(status_code=400, detail="No UUIDs provided")

    placeholders = ", ".join(["?"] * len(body.uuids))

    with get_db() as conn:
        ids = [
            r["id"]
            for r in conn.execute(
                f"SELECT id FROM devices WHERE uuid IN ({placeholders}) "
                f"AND deleted_at IS NOT NULL",
                body.uuids,
            ).fetchall()
        ]
        if not ids:
            return {"purged": 0, "total": len(body.uuids)}

    # v3.1.0: Sammel-Loeschen/"Papierkorb leeren" ist eine Massenaktion --
    # wie alle anderen vorher ein Schnappschuss.
    create_snapshot("trash_purge")
    with get_db() as conn:
        files = _purge_devices(conn, ids)
    _remove_files(files)
    return {"purged": len(ids), "total": len(body.uuids)}


class BulkFlagsBody(BaseModel):
    uuids: list[str]
    reviewed: bool | None = None
    focus: bool | None = None


@router.put("/bulk/flags")
def bulk_set_flags(body: BulkFlagsBody):
    """v3.2.0 (Roadmap Nr. 9): Pflegestand fuer viele Geraete setzen.

    Eigener Weg neben ``/bulk/update``: die Marker sind Arbeitsnotizen, kein
    Eingriff in die Geraetedaten -- deshalb ohne Schnappschuss und ohne
    Verlaufseintrag. Der Browser nutzt ihn auch, um Haekchen nachzureichen,
    die bis 3.1.1 nur lokal gespeichert waren.
    """
    if not body.uuids:
        raise HTTPException(status_code=400, detail="No UUIDs provided")
    sets = []
    params: list[Any] = []
    for flag in FLAG_FIELDS:
        value = getattr(body, flag)
        if value is not None:
            sets.append(f"{flag} = ?")
            params.append(1 if value else 0)
    if not sets:
        raise HTTPException(status_code=400, detail="No flags to set")
    sets.append("updated_at = datetime('now')")
    sets.append("sync_version = sync_version + 1")
    placeholders = ", ".join(["?"] * len(body.uuids))
    with get_db() as conn:
        cursor = conn.execute(
            f"UPDATE devices SET {', '.join(sets)} WHERE uuid IN ({placeholders}) AND deleted_at IS NULL",
            params + body.uuids,
        )
        return {"updated": cursor.rowcount, "total": len(body.uuids)}


@router.put("/bulk/update")
def bulk_update_devices(body: BulkUpdateBody):
    """Update multiple devices with the same field values."""
    if not body.uuids:
        raise HTTPException(status_code=400, detail="No UUIDs provided")

    update_data = body.updates.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    # v3.2.0: Sammelbearbeitung setzt jetzt auch "fest verbaut" und den
    # Pflegestand -- gleiche Saeuberung wie beim Einzelgeraet.
    for tri in TRI_STATE_FIELDS:
        if tri in update_data:
            update_data[tri] = _clean_ohne_ha(update_data[tri])
    for flag in FLAG_FIELDS:
        if flag in update_data:
            update_data[flag] = _clean_flag(update_data[flag])

    create_snapshot("bulk_update")

    sets = []
    params: list[Any] = []
    for k, v in update_data.items():
        sets.append(f"{k} = ?")
        params.append(v)
    sets.append("updated_at = datetime('now')")
    sets.append("sync_version = sync_version + 1")

    placeholders = ", ".join(["?"] * len(body.uuids))

    with get_db() as conn:
        # v2.5.0: snapshot old values per device for the history log.
        old_rows = dicts_from_rows(conn.execute(
            f"SELECT uuid, {', '.join(update_data.keys())} FROM devices "
            f"WHERE uuid IN ({placeholders}) AND deleted_at IS NULL",
            body.uuids,
        ).fetchall())
        old_by_uuid = {r["uuid"]: r for r in old_rows}

        cursor = conn.execute(
            f"UPDATE devices SET {', '.join(sets)} WHERE uuid IN ({placeholders}) AND deleted_at IS NULL",
            params + body.uuids,
        )

        for uuid_ in body.uuids:
            log_changes(conn, uuid_, old_by_uuid.get(uuid_), update_data, source="bulk")

        return {"updated": cursor.rowcount, "total": len(body.uuids)}


@router.post("/bulk/delete")
def bulk_delete_devices(body: BulkDeleteBody):
    """Soft-delete multiple devices."""
    if not body.uuids:
        raise HTTPException(status_code=400, detail="No UUIDs provided")

    create_snapshot("bulk_delete")

    placeholders = ", ".join(["?"] * len(body.uuids))

    with get_db() as conn:
        cursor = conn.execute(
            f"UPDATE devices SET deleted_at = datetime('now'), sync_version = sync_version + 1 "
            f"WHERE uuid IN ({placeholders}) AND deleted_at IS NULL",
            body.uuids,
        )
        import_exclusions.exclude_devices(conn, body.uuids)
        # Soft-delete photos
        conn.execute(
            f"UPDATE photos SET deleted_at = datetime('now') "
            f"WHERE device_id IN (SELECT id FROM devices WHERE uuid IN ({placeholders}))",
            body.uuids,
        )
        return {"deleted": cursor.rowcount, "total": len(body.uuids)}


class MergeBody(BaseModel):
    into: str


@router.get("/duplicates/list")
def list_duplicates():
    """v3.1.0 (Roadmap Nr. 12): aktive Geraete mit gleicher MAC. Das erste
    Geraet jeder Gruppe ist der Vorschlag, der bleibt (steuernde Integration
    vor Tracker wie FRITZ!Box)."""
    with get_db() as conn:
        return {"groups": find_duplicates(conn)}


@router.post("/duplicates/merge-all")
def merge_all_duplicates(background_tasks: BackgroundTasks):
    """Alle Vorschlaege der Dublettenliste auf einmal uebernehmen: je Gruppe
    gehen die weiteren Geraete im ersten auf. Box-Test 04.10.2026: 73 Gruppen,
    meist dasselbe Geraet von drei FRITZ!Boxen -- einzeln klicken ist dafuer
    keine Loesung. Ein Snapshot davor macht es umkehrbar."""
    create_snapshot("merge_all")
    merged = 0
    removed: list[str] = []
    targets: list[str] = []
    with get_db() as conn:
        for group in find_duplicates(conn):
            keep, *rest = group["devices"]
            for dev in rest:
                try:
                    merge_devices(conn, dev["uuid"], keep["uuid"])
                except (ValueError, LookupError):
                    continue
                merged += 1
                removed.append(dev["uuid"])
            targets.append(keep["uuid"])
        rows = [
            _build_device_response(dict_from_row(r), conn)
            for r in conn.execute(
                f"SELECT * FROM devices WHERE uuid IN ({','.join('?' * len(targets))})", targets,
            ).fetchall()
        ] if targets else []
    for u in removed:
        background_tasks.add_task(mqtt_remove_device, u)
    for dev in rows:
        background_tasks.add_task(publish_device, dev)
    return {"merged": merged, "groups": len(targets), "removed": removed}


@router.post("/{uuid}/merge")
def merge_device(uuid: str, body: MergeBody, background_tasks: BackgroundTasks):
    """v3.1.0 (Roadmap Nr. 15): Geraet ``uuid`` in ``body.into`` zusammenfuehren.
    Vorher Snapshot -- das Umhaengen von Fotos und Verlauf laesst sich sonst
    nicht zurueckdrehen."""
    create_snapshot("merge")
    with get_db() as conn:
        try:
            result = merge_devices(conn, uuid, body.into)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except LookupError as e:
            raise HTTPException(status_code=404, detail=str(e))
        row = dict_from_row(conn.execute("SELECT * FROM devices WHERE uuid = ?", (body.into,)).fetchone())
        target = _build_device_response(row, conn)
    background_tasks.add_task(mqtt_remove_device, uuid)
    background_tasks.add_task(publish_device, target)
    return {**result, "device": target}


@router.post("/bulk/delete-all")
def bulk_delete_all_devices():
    """Soft-delete *every* active device. Intended as a danger-zone reset
    button in the Settings page for users who want a fresh start after a
    bad import (classic case: pre-v2.5.2 self-import loops). Devices land
    in the trash and are recoverable for 30 days — no hard delete here.
    """
    create_snapshot("bulk_delete_all")

    with get_db() as conn:
        cursor = conn.execute(
            "UPDATE devices SET deleted_at = datetime('now'), "
            "sync_version = sync_version + 1 "
            "WHERE deleted_at IS NULL"
        )
        # Soft-delete photos of every row that was just soft-deleted.
        conn.execute(
            "UPDATE photos SET deleted_at = datetime('now') "
            "WHERE deleted_at IS NULL AND device_id IN ("
            "  SELECT id FROM devices WHERE deleted_at IS NOT NULL"
            ")"
        )
        return {"deleted": cursor.rowcount}
