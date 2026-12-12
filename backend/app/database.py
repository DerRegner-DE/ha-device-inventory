import sqlite3
from contextlib import contextmanager
from pathlib import Path

from app.config import settings

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS devices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    uuid TEXT UNIQUE NOT NULL,
    nr INTEGER,
    typ TEXT NOT NULL,
    bezeichnung TEXT NOT NULL,
    modell TEXT,
    hersteller TEXT,
    standort_area_id TEXT,
    standort_name TEXT,
    standort_floor_id TEXT,
    seriennummer TEXT,
    mac_adresse TEXT,
    ip_adresse TEXT,
    firmware TEXT,
    integration TEXT,
    stromversorgung TEXT,
    netzwerk TEXT,
    anschaffungsdatum TEXT,
    garantie_bis TEXT,
    funktion TEXT,
    anmerkungen TEXT,
    ha_entity_id TEXT,
    ha_device_id TEXT,
    ain_artikelnr TEXT,
    external_url TEXT,
    ohne_ha TEXT,
    ohne_ha_hinweis TEXT,
    schalter_gebrueckt TEXT,
    schalter_gebrueckt_hinweis TEXT,
    inventarnummer TEXT,
    sachgesamtheit TEXT,
    fest_verbaut TEXT,
    reviewed INTEGER NOT NULL DEFAULT 0,
    focus INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    deleted_at TEXT,
    sync_version INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS photos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    uuid TEXT UNIQUE NOT NULL,
    device_id INTEGER NOT NULL REFERENCES devices(id),
    filename TEXT NOT NULL,
    mime_type TEXT NOT NULL DEFAULT 'image/jpeg',
    caption TEXT,
    is_primary INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    deleted_at TEXT
);

CREATE TABLE IF NOT EXISTS ha_areas (
    area_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    floor_id TEXT,
    floor_name TEXT,
    icon TEXT,
    last_synced TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    uuid TEXT UNIQUE NOT NULL,
    device_id INTEGER NOT NULL REFERENCES devices(id),
    filename TEXT NOT NULL,
    mime_type TEXT NOT NULL,
    file_size INTEGER,
    caption TEXT,
    url TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    deleted_at TEXT
);

CREATE TABLE IF NOT EXISTS sync_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type TEXT NOT NULL,
    entity_uuid TEXT NOT NULL,
    action TEXT NOT NULL,
    payload TEXT,
    synced_at TEXT,
    client_id TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS device_categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    label_key TEXT,
    icon TEXT,
    is_custom INTEGER NOT NULL DEFAULT 0,
    sort_order INTEGER NOT NULL DEFAULT 999,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    deleted_at TEXT
);

CREATE TABLE IF NOT EXISTS app_settings (
    key TEXT PRIMARY KEY,
    value TEXT,
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


BUILTIN_CATEGORIES: list[tuple[str, str, str | None]] = [
    # (name, label_key, icon)
    ("Router", "types.router", "mdi:router-wireless"),
    ("Repeater", "types.repeater", "mdi:wifi-strength-2"),
    ("Powerline", "types.powerline", "mdi:power-plug"),
    ("DECT Repeater", "types.dect_repeater", "mdi:phone"),
    ("Steckdose", "types.outlet", "mdi:power-socket-de"),
    ("Lichtschalter", "types.light_switch", "mdi:light-switch"),
    ("Leuchtmittel", "types.light_bulb", "mdi:lightbulb"),
    ("Aktor/Relais", "types.relay", "mdi:electric-switch"),
    ("Schalter/Taster", "types.switch_button", "mdi:gesture-tap-button"),
    ("Rollladen", "types.shutter", "mdi:window-shutter"),
    ("Thermostat", "types.thermostat", "mdi:thermostat"),
    ("Controller/Gateway", "types.controller", "mdi:router-network"),
    ("Kamera", "types.camera", "mdi:cctv"),
    ("Türklingel", "types.doorbell", "mdi:doorbell"),
    ("Gong", "types.chime", "mdi:bell-ring"),
    ("Schloss", "types.lock", "mdi:lock"),
    ("Alarmanlage", "types.alarm", "mdi:shield-home"),
    ("Sprachassistent", "types.voice_assistant", "mdi:microphone"),
    ("Smart TV", "types.smart_tv", "mdi:television"),
    ("Streaming", "types.streaming", "mdi:cast"),
    ("Display", "types.display", "mdi:monitor"),
    ("Tablet", "types.tablet", "mdi:tablet"),
    ("Lautsprecher", "types.speaker", "mdi:speaker"),
    ("Haushaltsgerät", "types.appliance", "mdi:washing-machine"),
    ("Mähroboter", "types.mower", "mdi:robot-mower"),
    ("Bewässerung", "types.irrigation", "mdi:sprinkler"),
    ("Ventilator", "types.fan", "mdi:fan"),
    ("Fernbedienung", "types.remote", "mdi:remote"),
    ("Drucker", "types.printer", "mdi:printer"),
    ("Sensor", "types.sensor", "mdi:motion-sensor"),
    ("Smartphone", "types.smartphone", "mdi:cellphone"),
    ("Sonstiges", "types.other", "mdi:devices"),
]


def _ensure_dirs() -> None:
    settings.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    settings.PHOTOS_DIR.mkdir(parents=True, exist_ok=True)


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(settings.DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


@contextmanager
def get_db():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _migrate_db(conn: sqlite3.Connection) -> None:
    """Run schema migrations for existing databases."""
    # Check existing columns in devices table
    cols = {row[1] for row in conn.execute("PRAGMA table_info(devices)").fetchall()}

    # v2.1.0: Add reviewed column
    if "reviewed" not in cols:
        conn.execute("ALTER TABLE devices ADD COLUMN reviewed INTEGER NOT NULL DEFAULT 0")

    # v2.1.0: Create documents table if missing
    tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    if "documents" not in tables:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uuid TEXT UNIQUE NOT NULL,
                device_id INTEGER NOT NULL REFERENCES devices(id),
                filename TEXT NOT NULL,
                mime_type TEXT NOT NULL,
                file_size INTEGER,
                caption TEXT,
                url TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                deleted_at TEXT
            )
        """)

    # v2.4.0: Seed device_categories with builtin types on first run.
    tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    if "device_categories" in tables:
        cat_count = conn.execute("SELECT COUNT(*) FROM device_categories").fetchone()[0]
        if cat_count == 0:
            for i, (name, label_key, icon) in enumerate(BUILTIN_CATEGORIES):
                conn.execute(
                    "INSERT INTO device_categories (name, label_key, icon, is_custom, sort_order) "
                    "VALUES (?, ?, ?, 0, ?)",
                    (name, label_key, icon, i),
                )

    # v2.5.0: parent_uuid for Shelly-style multi-channel devices that HA
    # exposes as separate devices but belong together physically.
    cols = {row[1] for row in conn.execute("PRAGMA table_info(devices)").fetchall()}
    if "parent_uuid" not in cols:
        conn.execute("ALTER TABLE devices ADD COLUMN parent_uuid TEXT")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_devices_parent_uuid ON devices(parent_uuid)")

    # v2.5.0: device_history — per-field audit trail so users can see
    # "who/when changed typ from X to Y" and roll back individual edits.
    # Kept slim: only tracked fields (not every updated_at bump).
    tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    if "device_history" not in tables:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS device_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_uuid TEXT NOT NULL,
                field TEXT NOT NULL,
                old_value TEXT,
                new_value TEXT,
                source TEXT,  -- 'user' | 'ha_import' | 'recategorize' | 'bulk' | 'restore'
                changed_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_device_history_uuid ON device_history(device_uuid)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_device_history_changed_at ON device_history(changed_at)")

    # v2.5.0: attachments — per-device installation photos with captions
    # (forum-requested feature). Distinct from the existing ``photos`` table which
    # holds a single representative image per device; attachments are many,
    # captioned, and intended for Einbauort-Doku.
    if "attachments" not in tables:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS attachments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uuid TEXT UNIQUE NOT NULL,
                device_id INTEGER NOT NULL REFERENCES devices(id),
                filename TEXT NOT NULL,
                mime_type TEXT NOT NULL DEFAULT 'image/jpeg',
                caption TEXT,
                sort_order INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                deleted_at TEXT
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_attachments_device ON attachments(device_id)")


    # v3.0.0: Uebergabe-Doku. Drei Felder, die aus dem Inventar eine
    # Uebergabe-Unterlage machen:
    #   external_url    - Deep-Link auf ein externes System (Paperless-ngx,
    #                     Hersteller-Handbuch, Wiki).
    #   ohne_ha         - 'yes' | 'no' | NULL: Funktioniert die Grundfunktion
    #                     des Geraets auch ohne laufendes Home Assistant?
    #                     Wer die Anlage uebernimmt, muss wissen, was beim
    #                     Abschalten der Zentrale stehen bleibt.
    #   ohne_ha_hinweis - Freitext dazu ("Schalter direkt an der Wand",
    #                     "nur ueber App bedienbar").
    cols = {row[1] for row in conn.execute("PRAGMA table_info(devices)").fetchall()}
    # v3.1.0 (Roadmap Nr. 19, Forum 92177): Wandschalter ueberbrueckt?
    #   schalter_gebrueckt         - 'yes' | 'no' | NULL, sprachneutral wie ohne_ha.
    #                                Wer zurueckbaut, muss wissen, welcher
    #                                Lichtschalter ueberbrueckt wurde, sonst geht
    #                                die "dumme" Lampe nicht mehr.
    #   schalter_gebrueckt_hinweis - welcher Schalter/welche Dose -- oder dass es
    #                                eine Aktor-Einstellung ist (Shelly detached).
    # v3.2.0 (Forum #93): eigene Inventarnummer des Nutzers (Text, damit
    # fuehrende Nullen wie "0001" erhalten bleiben) und die Ausnahme
    # "Sachgesamtheit" ('yes' | 'no' | NULL): Geraete, die zusammen ein
    # Inventargut bilden, duerfen dieselbe Nummer tragen.
    # v3.2.0 (Roadmap Nr. 26): fest_verbaut - 'yes' | 'no' | NULL. Steckdose,
    # Lichtschalter, UP-Aktor bleiben beim Auszug im Haus und brauchen beim
    # Rueckbau einen Elektriker; ein Zwischenstecker nicht.
    for col in ("external_url", "ohne_ha", "ohne_ha_hinweis",
                "schalter_gebrueckt", "schalter_gebrueckt_hinweis",
                "inventarnummer", "sachgesamtheit", "fest_verbaut"):
        if col not in cols:
            conn.execute(f"ALTER TABLE devices ADD COLUMN {col} TEXT")

    # v3.2.0 (Roadmap Nr. 9): Marker "im Fokus behalten" neben dem
    # Geprueft-Haekchen (``reviewed``, seit v2.1.0 in der Tabelle).
    if "focus" not in cols:
        conn.execute("ALTER TABLE devices ADD COLUMN focus INTEGER NOT NULL DEFAULT 0")

    # v3.1.0 (Roadmap Nr. 12/15): weitere HA-Geraete-IDs desselben physischen
    # Geraets. Seit HA 2026.8 legt z. B. die FRITZ!Box-Integration fuer einen
    # Shelly einen eigenen Registry-Eintrag an. Der zweite Eintrag wird nicht
    # verworfen, sondern hier als Alias des Inventar-Geraets gefuehrt -- so
    # legt ihn der naechste Import nicht wieder neu an.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS device_aliases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_uuid TEXT NOT NULL,
            ha_device_id TEXT NOT NULL UNIQUE,
            integration TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_device_aliases_uuid ON device_aliases(device_uuid)")

    # v3.2.0 (Roadmap Nr. 32, GitHub #28): bewusst entfernte HA-Geraete vom
    # Folge-Import ausschliessen.
    from app.services import import_exclusions
    import_exclusions.migrate(conn)


def init_db() -> None:
    _ensure_dirs()
    with get_db() as conn:
        conn.executescript(SCHEMA_SQL)
        _migrate_db(conn)


def dict_from_row(row: sqlite3.Row | None) -> dict | None:
    if row is None:
        return None
    return dict(row)


def dicts_from_rows(rows: list[sqlite3.Row]) -> list[dict]:
    return [dict(r) for r in rows]
