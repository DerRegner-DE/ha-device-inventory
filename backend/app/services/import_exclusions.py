"""v3.2.0 (Roadmap Nr. 32, GitHub #28): HA-Geraete, die der Nutzer bewusst
entfernt hat, kommen beim naechsten HA-Import nicht wieder herein.

Bis 3.1.1 glich der Import nur gegen aktive Geraete ab (``deleted_at IS NULL``).
Alles, was im Papierkorb lag oder endgueltig geloescht war, wurde beim
Folge-Import neu angelegt -- wer nach dem ersten Import aufgeraeumt hatte,
musste nach jedem Import von vorn anfangen.

Ausgeschlossen wird nach *Absicht*, nicht nach Zustand:

- ``trash``    -- der Nutzer hat das Geraet einzeln oder per Auswahl geloescht.
                  Wird beim Wiederherstellen wieder aufgehoben.
- ``deleted``  -- endgueltig aus dem Papierkorb geloescht (von Hand oder nach
                  30 Tagen). Bleibt, bis der Nutzer es in den Einstellungen aufhebt.
- ``declined`` -- in der Import-Vorschau bewusst nicht angehakt.

Sammel-Resets ("Alle Geraete in den Papierkorb", Excel-Import "Ersetzen",
Zusammenfuehren, Aufraeumer) schliessen NICHTS aus: wer alles wegwirft, will
danach in der Regel frisch importieren.
"""

from __future__ import annotations

TRASH = "trash"
DELETED = "deleted"
DECLINED = "declined"

TABLE_SQL = """
    CREATE TABLE IF NOT EXISTS import_exclusions (
        ha_device_id TEXT PRIMARY KEY,
        device_uuid TEXT,
        bezeichnung TEXT,
        reason TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT (datetime('now'))
    )
"""


def migrate(conn) -> None:
    """Tabelle anlegen. Beim ersten Anlegen werden Geraete, die schon im
    Papierkorb liegen, als ``trash`` uebernommen -- genau der Fall aus #28."""
    existed = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'import_exclusions'"
    ).fetchone()
    conn.execute(TABLE_SQL)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_import_excl_uuid ON import_exclusions(device_uuid)")
    if existed:
        return
    cols = {r[1] for r in conn.execute("PRAGMA table_info(devices)").fetchall()}
    if not {"ha_device_id", "deleted_at", "bezeichnung"} <= cols:
        return  # sehr alte DB ohne HA-Spalten: nichts zu uebernehmen
    conn.execute(
        "INSERT OR IGNORE INTO import_exclusions (ha_device_id, device_uuid, bezeichnung, reason) "
        "SELECT ha_device_id, uuid, bezeichnung, ? FROM devices "
        "WHERE deleted_at IS NOT NULL AND ha_device_id IS NOT NULL AND ha_device_id != ''",
        (TRASH,),
    )
    conn.execute(
        "INSERT OR IGNORE INTO import_exclusions (ha_device_id, device_uuid, bezeichnung, reason) "
        "SELECT a.ha_device_id, d.uuid, d.bezeichnung, ? FROM device_aliases a "
        "JOIN devices d ON d.uuid = a.device_uuid WHERE d.deleted_at IS NOT NULL",
        (TRASH,),
    )


def exclude_devices(conn, uuids: list[str], reason: str = TRASH) -> int:
    """Haupt-ID und alle Zweit-IDs (Aliase) der Geraete ausschliessen. Ein
    bestehender Eintrag wird nicht ueberschrieben."""
    if not uuids:
        return 0
    ph = ", ".join(["?"] * len(uuids))
    before = conn.total_changes
    conn.execute(
        "INSERT OR IGNORE INTO import_exclusions (ha_device_id, device_uuid, bezeichnung, reason) "
        f"SELECT ha_device_id, uuid, bezeichnung, ? FROM devices WHERE uuid IN ({ph}) "
        "AND ha_device_id IS NOT NULL AND ha_device_id != ''",
        [reason, *uuids],
    )
    conn.execute(
        "INSERT OR IGNORE INTO import_exclusions (ha_device_id, device_uuid, bezeichnung, reason) "
        "SELECT a.ha_device_id, d.uuid, d.bezeichnung, ? FROM device_aliases a "
        f"JOIN devices d ON d.uuid = a.device_uuid WHERE d.uuid IN ({ph})",
        [reason, *uuids],
    )
    return conn.total_changes - before


def release_restored(conn, uuids: list[str]) -> None:
    """Wiederhergestellte Geraete sind wieder aktiv -- ihr Papierkorb-Ausschluss
    entfaellt (der Import erkennt sie dann ohnehin als vorhanden)."""
    if not uuids:
        return
    ph = ", ".join(["?"] * len(uuids))
    conn.execute(
        f"DELETE FROM import_exclusions WHERE reason = ? AND device_uuid IN ({ph})",
        [TRASH, *uuids],
    )


def mark_purged(conn, uuids: list[str]) -> None:
    """Endgueltig geloescht: ``trash`` wird ``deleted``. Geraete, die ohne
    Ausschluss im Papierkorb lagen (Sammel-Reset), bleiben ohne Ausschluss."""
    if not uuids:
        return
    ph = ", ".join(["?"] * len(uuids))
    conn.execute(
        f"UPDATE import_exclusions SET reason = ? WHERE reason = ? AND device_uuid IN ({ph})",
        [DELETED, TRASH, *uuids],
    )


def decline(conn, ha_device_id: str, bezeichnung: str | None) -> None:
    conn.execute(
        "INSERT OR IGNORE INTO import_exclusions (ha_device_id, device_uuid, bezeichnung, reason) "
        "VALUES (?, NULL, ?, ?)",
        (ha_device_id, bezeichnung, DECLINED),
    )


def excluded_ids(conn) -> set[str]:
    return {r[0] for r in conn.execute("SELECT ha_device_id FROM import_exclusions").fetchall()}


def list_exclusions(conn) -> list[dict]:
    rows = conn.execute(
        "SELECT ha_device_id, device_uuid, bezeichnung, reason, created_at "
        "FROM import_exclusions ORDER BY created_at DESC, bezeichnung"
    ).fetchall()
    return [dict(r) for r in rows]


def lift(conn, ha_device_ids: list[str] | None) -> int:
    """Ausschluss aufheben. ``None`` hebt alle auf, die nicht ``trash`` sind:
    ein Geraet, das noch im Papierkorb liegt, wird wiederhergestellt statt
    neu importiert -- sonst stuende es danach doppelt da."""
    if ha_device_ids is None:
        cur = conn.execute("DELETE FROM import_exclusions WHERE reason != ?", (TRASH,))
        return cur.rowcount
    if not ha_device_ids:
        return 0
    ph = ", ".join(["?"] * len(ha_device_ids))
    cur = conn.execute(
        f"DELETE FROM import_exclusions WHERE reason != ? AND ha_device_id IN ({ph})",
        [TRASH, *ha_device_ids],
    )
    return cur.rowcount
