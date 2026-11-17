"""FastAPI application for Geraeteverwaltung backend."""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import logging
import os
import platform
import re
import time
import uuid
from collections import deque
from contextlib import asynccontextmanager
from pathlib import Path

import aiohttp
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.config import settings
from app.database import init_db
from app import license_v2
from app.routers import devices, photos, documents, sync, export, import_data, ha_proxy, categories, snapshots, attachments, history
from app.routers import settings as settings_router
from app.services.device_sync import sync_ha_areas


def _detect_version() -> str:
    """Resolve add-on version from env (set by Docker build arg), falling back to
    parsing addon/config.yaml when running locally without the build arg."""
    env = os.environ.get("ADDON_VERSION", "").strip()
    if env and env != "dev":
        return env
    for candidate in (Path("/app/addon_config.yaml"), Path(__file__).parent.parent.parent / "addon" / "config.yaml"):
        try:
            for line in candidate.read_text(encoding="utf-8").splitlines():
                if line.startswith("version:"):
                    return line.split(":", 1)[1].strip().strip('"').strip("'")
        except OSError:
            continue
    return env or "dev"


APP_VERSION = _detect_version()

# In-memory ring buffer for the diagnostic report.
# Captures the last 300 log lines across all loggers so users can include
# recent activity when reporting a problem, without needing host-level log access.
_LOG_RING: deque[str] = deque(maxlen=300)


class _RingBufferHandler(logging.Handler):
    """Appends formatted log records to the ring buffer."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            _LOG_RING.append(self.format(record))
        except Exception:
            pass


_LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"

logging.basicConfig(level=logging.INFO, format=_LOG_FORMAT)

_ring_handler = _RingBufferHandler()
_ring_handler.setFormatter(logging.Formatter(_LOG_FORMAT))
logging.getLogger().addHandler(_ring_handler)

logger = logging.getLogger(__name__)


async def _initial_ha_sync() -> None:
    """Run initial HA area sync in the background."""
    try:
        await asyncio.sleep(2)  # Give HA a moment
        result = await sync_ha_areas()
        logger.info("Initial HA area sync: %s", result)
    except Exception as e:
        logger.warning("Initial HA sync failed (will retry on demand): %s", e)


async def _trash_retention_loop() -> None:
    from app.routers.devices import purge_expired_trash

    while True:
        try:
            purged = purge_expired_trash()
            if purged:
                logger.info("Papierkorb: %d Geraete nach Ablauf der Frist endgueltig geloescht", purged)
        except Exception as e:  # nie die App stoppen
            logger.warning("Papierkorb-Bereinigung fehlgeschlagen: %s", e)
        await asyncio.sleep(24 * 3600)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Initializing database at %s", settings.DB_PATH)
    init_db()
    logger.info("Database initialized")

    # Load MQTT settings from persistent file
    mqtt_settings_file = Path(settings.DB_PATH).parent / "mqtt_settings.json"
    if mqtt_settings_file.exists():
        try:
            mqtt_data = json.loads(mqtt_settings_file.read_text(encoding="utf-8"))
            settings.MQTT_DISCOVERY_ENABLED = mqtt_data.get("enabled", False)
            logger.info("MQTT Discovery: %s", "enabled" if settings.MQTT_DISCOVERY_ENABLED else "disabled")
        except Exception:
            pass
    logger.info("Photos directory: %s", settings.PHOTOS_DIR)

    # Run MQTT connectivity test at startup (diagnostic only; does not block startup)
    if settings.MQTT_DISCOVERY_ENABLED:
        try:
            from app.services.mqtt_discovery import test_connection as mqtt_test
            asyncio.create_task(mqtt_test())
        except Exception as e:
            logger.warning("MQTT startup test could not be scheduled: %s", e)

    # v3.1.0: Papierkorb nach 30 Tagen leeren -- beim Start und danach taeglich.
    asyncio.create_task(_trash_retention_loop())

    # Start HA sync in background (non-blocking)
    if settings.HA_TOKEN:
        asyncio.create_task(_initial_ha_sync())
        logger.info("HA sync task started (token configured)")
    else:
        logger.warning("HA_TOKEN not set - HA proxy endpoints will fail")

    yield

    # Shutdown
    logger.info("Shutting down Geraeteverwaltung backend")


app = FastAPI(
    title="Geraeteverwaltung API",
    description="Device inventory management for Home Assistant",
    version=APP_VERSION,
    lifespan=lifespan,
)

# Middleware to handle HA Ingress X-Ingress-Path header
@app.middleware("http")
async def ingress_middleware(request: Request, call_next):
    ingress_path = request.headers.get("X-Ingress-Path", "")
    request.state.ingress_path = ingress_path
    response = await call_next(request)
    return response


# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers under /api prefix
app.include_router(devices.router, prefix="/api")
app.include_router(photos.router, prefix="/api")
app.include_router(documents.router, prefix="/api")
app.include_router(sync.router, prefix="/api")
app.include_router(export.router, prefix="/api")
app.include_router(import_data.router, prefix="/api")
app.include_router(ha_proxy.router, prefix="/api")
app.include_router(categories.router, prefix="/api")
app.include_router(snapshots.router, prefix="/api")
app.include_router(attachments.router, prefix="/api")
app.include_router(history.router, prefix="/api")
app.include_router(settings_router.router, prefix="/api")


@app.get("/api/health")
async def health_check():
    from app.services.ha_client import get_ha_version

    return {
        "status": "ok",
        "version": APP_VERSION,
        "ha_url": settings.HA_URL,
        "ha_token_configured": bool(settings.HA_TOKEN),
        # v3.0.0: fuellt das zweite Pflichtfeld des GitHub-Bug-Formulars vor.
        "ha_version": await get_ha_version(),
    }


# ----- MQTT Discovery endpoints ------------------------------------------------

from app.services.mqtt_discovery import (
    sync_all_devices as mqtt_sync_all,
    publish_device as mqtt_publish,
    test_connection as mqtt_test_connection,
    purge_discovery as mqtt_purge_discovery,
)


class MqttSettingsBody(BaseModel):
    enabled: bool


@app.get("/api/mqtt/status")
def mqtt_status():
    return {
        "enabled": settings.MQTT_DISCOVERY_ENABLED,
        "host": settings.MQTT_HOST,
        "port": settings.MQTT_PORT,
    }


@app.post("/api/mqtt/settings")
def mqtt_settings(body: MqttSettingsBody):
    # Toggle is stored as environment variable override in a settings file
    settings_file = Path(settings.DB_PATH).parent / "mqtt_settings.json"
    data = {}
    if settings_file.exists():
        try:
            data = json.loads(settings_file.read_text(encoding="utf-8"))
        except Exception:
            pass
    data["enabled"] = body.enabled
    settings_file.parent.mkdir(parents=True, exist_ok=True)
    settings_file.write_text(json.dumps(data), encoding="utf-8")
    # Update runtime setting
    settings.MQTT_DISCOVERY_ENABLED = body.enabled
    return {"ok": True, "enabled": body.enabled}


@app.post("/api/mqtt/test")
async def mqtt_test():
    """Try to connect to the configured MQTT broker and return diagnostic info.

    Useful when the add-on log does not show a clear connection error
    (e.g. external broker with auth or network issue).
    """
    return await mqtt_test_connection()


@app.post("/api/mqtt/sync")
async def mqtt_sync():
    """Publish all inventory devices to HA via MQTT discovery."""
    from app.database import get_db, dicts_from_rows

    with get_db() as conn:
        rows = dicts_from_rows(
            conn.execute("SELECT * FROM devices WHERE deleted_at IS NULL").fetchall()
        )
    result = await mqtt_sync_all(rows)
    return result


class MqttPurgeBody(BaseModel):
    """v2.6.0 (Forum-Report): scope='orphans' clears MQTT-Discovery topics
    for devices that the inventory no longer knows about (hard-deleted but
    the broker still has retained config payloads). scope='all' clears
    everything we ever published — useful when the user wants to disable
    MQTT-Discovery completely and start clean.
    """
    scope: str = "orphans"


@app.post("/api/mqtt/purge-discovery")
async def mqtt_purge(body: MqttPurgeBody):
    """Clean up retained MQTT-Discovery messages on the broker.

    Forum context: a community report described 282 retained discovery
    topics under ``homeassistant/+/geraeteverwaltung/+/config`` that
    survived even after emptying the inventory's trash. Until now, the
    only way to clear them was MQTT Explorer — manual topic-by-topic.
    This endpoint does the same in one call: subscribe → collect
    retained → publish empty payload to each.
    """
    from app.database import get_db

    with get_db() as conn:
        rows = conn.execute(
            "SELECT uuid FROM devices WHERE deleted_at IS NULL"
        ).fetchall()
        active_uuids = {r["uuid"] for r in rows}

    result = await mqtt_purge_discovery(body.scope, active_uuids)
    return result


# ----- License storage & validation endpoints --------------------------------

LICENSE_FILE = Path(settings.DB_PATH).parent / "license.json"
VERIFY_KEY = "gv-pro-2024-DerRegner"


class LicenseKeyBody(BaseModel):
    key: str


class LicenseValidateBody(BaseModel):
    key: str


def _read_license_file() -> dict:
    try:
        if LICENSE_FILE.exists():
            return json.loads(LICENSE_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}


def _write_license_file(data: dict) -> None:
    LICENSE_FILE.parent.mkdir(parents=True, exist_ok=True)
    LICENSE_FILE.write_text(json.dumps(data), encoding="utf-8")


TRIAL_DURATION_DAYS = 180  # 6 months
TRIAL_ENABLED = False  # Disabled during beta testing phase - enable later


def _get_trial_info() -> dict:
    """Get trial status. Auto-initializes trial_start on first call."""
    if not TRIAL_ENABLED:
        return {"trial_active": False, "trial_remaining_days": 0, "trial_start": 0}

    data = _read_license_file()
    import time

    # If no trial_start yet, set it now (first install)
    if "trial_start" not in data:
        data["trial_start"] = time.time()
        _write_license_file(data)

    trial_start = data["trial_start"]
    elapsed_days = (time.time() - trial_start) / 86400
    remaining_days = max(0, TRIAL_DURATION_DAYS - elapsed_days)
    trial_active = remaining_days > 0

    return {
        "trial_active": trial_active,
        "trial_remaining_days": int(remaining_days),
        "trial_start": trial_start,
    }


@app.get("/api/license")
def get_license():
    data = _read_license_file()
    trial = _get_trial_info()
    return {
        "key": data.get("key", ""),
        "trial_active": trial["trial_active"],
        "trial_remaining_days": trial["trial_remaining_days"],
    }


@app.post("/api/license")
def set_license(body: LicenseKeyBody):
    data = _read_license_file()
    data["key"] = body.key
    _write_license_file(data)
    return {"ok": True}


def _hmac_sha256(message: str, secret: str) -> str:
    return hmac.new(
        secret.encode("utf-8"),
        message.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def _base64url_decode(s: str) -> str:
    import base64

    # Restore base64url → standard base64 alphabet first, then pad.
    s = s.replace("-", "+").replace("_", "/")
    remainder = len(s) % 4
    if remainder:
        s += "=" * (4 - remainder)
    return base64.b64decode(s).decode("utf-8")


@app.post("/api/license/validate")
def validate_license(body: LicenseValidateBody):
    """Validate a license key server-side (for HTTP contexts without crypto.subtle).
    Also supports trial mode: if key is empty but trial is active, return Pro."""
    try:
        key = body.key.strip()

        # Trial mode: no key but trial is active
        if not key:
            trial = _get_trial_info()
            if trial["trial_active"]:
                return {
                    "valid": True,
                    "tier": "pro",
                    "email": "trial",
                    "exp": trial["trial_start"] + TRIAL_DURATION_DAYS * 86400,
                    "features": [
                        "unlimited_devices", "multilingual", "excel",
                        "ha_sync", "camera", "barcode",
                    ],
                    "trial": True,
                    "trial_remaining_days": trial["trial_remaining_days"],
                }
            return {"valid": False, "tier": "free", "features": []}
        dot_idx = key.index(".")
        payload_b64 = key[:dot_idx]
        sig_b64 = key[dot_idx + 1:]

        payload_json = _base64url_decode(payload_b64)
        expected_sig = _hmac_sha256(payload_json, VERIFY_KEY)
        # sig_b64 is base64url-encoded hex string from frontend
        provided_sig_raw = _base64url_decode(sig_b64)
        # Compare: frontend sends hex-encoded HMAC as base64url, so decode gives hex string
        if provided_sig_raw != expected_sig:
            return {"valid": False, "tier": "free", "features": []}

        payload = json.loads(payload_json)

        if payload.get("tier") != "pro":
            return {"valid": False, "tier": "free", "features": []}

        import time
        exp = payload.get("exp", 0)
        if not isinstance(exp, (int, float)) or exp < time.time():
            return {
                "valid": False,
                "tier": "free",
                "email": payload.get("email"),
                "exp": exp,
                "features": [],
            }

        features = payload.get("features") or [
            "unlimited_devices", "multilingual", "excel",
            "ha_sync", "camera", "barcode",
        ]
        return {
            "valid": True,
            "tier": "pro",
            "email": payload.get("email"),
            "exp": exp,
            "features": features,
        }
    except Exception:
        return {"valid": False, "tier": "free", "features": []}


# ----- Lemon Squeezy License API proxy ----------------------------------------

LS_API_BASE = "https://api.lemonsqueezy.com/v1/licenses"
ALL_PRO_FEATURES = [
    "unlimited_devices", "multilingual", "excel",
    "ha_sync", "camera", "barcode",
]


def _ls_response_to_license_info(data: dict, instance_id: str | None = None) -> dict:
    """Convert a Lemon Squeezy API response to our LicenseInfo format."""
    license_key = data.get("license_key", {})
    meta = data.get("meta", {})
    status = license_key.get("status", "")
    valid = status in ("active", "inactive")

    # Verify this key belongs to our store/product.
    # NOTE: store_id and product_id live in `meta`, NOT in `license_key`.
    # (Prior versions looked them up in license_key and therefore got 0, which
    #  caused every LS activation to be reported as "invalid" client-side even
    #  though the LS API had already consumed an activation slot.)
    if valid:
        try:
            if int(meta.get("store_id", 0)) != settings.LS_STORE_ID:
                valid = False
            if int(meta.get("product_id", 0)) != settings.LS_PRODUCT_ID:
                valid = False
        except (TypeError, ValueError):
            valid = False

    result = {
        "valid": valid,
        "tier": "pro" if valid else "free",
        "email": meta.get("customer_email", ""),
        "features": ALL_PRO_FEATURES if valid else [],
        "key_status": status,
        "activation_usage": license_key.get("activation_usage", 0),
        "activation_limit": license_key.get("activation_limit", 0),
    }
    if instance_id:
        result["instance_id"] = instance_id
    return result


@app.post("/api/license/ls-activate")
async def ls_activate(body: LicenseKeyBody):
    """Activate a Lemon Squeezy license key."""
    key = body.key.strip()
    if not key:
        return {"valid": False, "tier": "free", "features": [], "error": "Empty key"}

    # v3.2.0: GV2-Schluessel und bekannte LS-Bestandsschluessel offline.
    offline = license_v2.offline_license(key)
    if offline is not None:
        license_data = _read_license_file()
        same_key = license_v2.normalize(license_data.get("key", "")) == license_v2.normalize(key)
        instance_id = (license_data.get("instance_id") if same_key else None) or uuid.uuid4().hex
        allowed, reason = await license_v2.register_activation(key, instance_id)
        if not allowed:
            return {
                "valid": False, "tier": "free", "features": [],
                "error": f"Activation limit reached ({license_v2.ACTIVATION_LIMIT} installations). "
                         "Remove the license on another installation first.",
            }
        result = {**offline, "instance_id": instance_id}
        license_data.update({
            "key": key, "type": offline["source"], "instance_id": instance_id,
            "cached_validation": result, "activation_check": reason,
        })
        _write_license_file(license_data)
        return result

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{LS_API_BASE}/activate",
                json={
                    "license_key": key,
                    "instance_name": "Home Assistant",
                },
                timeout=aiohttp.ClientTimeout(total=10),
            ) as resp:
                data = await resp.json()

                if resp.status != 200:
                    error_msg = data.get("error", "Activation failed")
                    return {
                        "valid": False,
                        "tier": "free",
                        "features": [],
                        "error": error_msg,
                    }

                instance = data.get("instance", {})
                instance_id = instance.get("id", "")

                result = _ls_response_to_license_info(data, instance_id)

                if result["valid"]:
                    # Store key + instance_id + cached validation in license.json
                    license_data = _read_license_file()
                    license_data["key"] = key
                    license_data["type"] = "ls"
                    license_data["instance_id"] = instance_id
                    license_data["cached_validation"] = result
                    _write_license_file(license_data)

                return result

    except asyncio.TimeoutError:
        return {"valid": False, "tier": "free", "features": [], "error": "Timeout"}
    except Exception as e:
        logger.error("LS activate error: %s", e)
        return {"valid": False, "tier": "free", "features": [], "error": str(e)}


@app.post("/api/license/ls-validate")
async def ls_validate(body: LicenseKeyBody):
    """Validate a Lemon Squeezy license key (check current status)."""
    key = body.key.strip()
    if not key:
        return {"valid": False, "tier": "free", "features": []}

    # First try cached validation (for offline use)
    license_data = _read_license_file()
    cached = license_data.get("cached_validation")

    # v3.2.0: bekannte Schluessel ohne Netz pruefen -- kein LS-Aufruf mehr.
    # Bestandsinstallationen wechseln dabei still auf den Offline-Weg.
    offline = license_v2.offline_license(key)
    if offline is not None:
        result = {**offline, "instance_id": license_data.get("instance_id", "")}
        if license_data.get("type") != offline["source"] or cached != result:
            license_data.update({"type": offline["source"], "cached_validation": result})
            _write_license_file(license_data)
        return result

    try:
        async with aiohttp.ClientSession() as session:
            payload = {"license_key": key}
            instance_id = license_data.get("instance_id", "")
            if instance_id:
                payload["instance_id"] = instance_id

            async with session.post(
                f"{LS_API_BASE}/validate",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=10),
            ) as resp:
                data = await resp.json()

                if resp.status != 200:
                    # API error - fall back to cached result
                    if cached:
                        return cached
                    return {"valid": False, "tier": "free", "features": []}

                result = _ls_response_to_license_info(data, instance_id)

                # Update cache
                if result["valid"]:
                    license_data["cached_validation"] = result
                    _write_license_file(license_data)

                return result

    except Exception:
        # Network error - return cached result for offline use
        if cached:
            return cached
        return {"valid": False, "tier": "free", "features": []}


@app.post("/api/license/ls-deactivate")
async def ls_deactivate(body: LicenseKeyBody):
    """Deactivate a Lemon Squeezy license key instance."""
    key = body.key.strip()
    license_data = _read_license_file()
    instance_id = license_data.get("instance_id", "")

    if not key or not instance_id:
        return {"deactivated": False, "error": "No active instance"}

    # v3.2.0: Offline-Schluessel -- Platz beim Lizenzdienst freigeben
    # (best effort), lokal immer entfernen.
    if license_v2.offline_license(key) is not None:
        await license_v2.release_activation(key, instance_id)
        _write_license_file({})
        return {"deactivated": True}

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{LS_API_BASE}/deactivate",
                json={
                    "license_key": key,
                    "instance_id": instance_id,
                },
                timeout=aiohttp.ClientTimeout(total=10),
            ) as resp:
                data = await resp.json()
                deactivated = data.get("deactivated", False)

                if deactivated:
                    # Clear local license data
                    _write_license_file({})

                return {"deactivated": deactivated}

    except Exception as e:
        logger.error("LS deactivate error: %s", e)
        return {"deactivated": False, "error": str(e)}


# ----- Diagnostic report ------------------------------------------------------

# Regex patterns and the sanitize function live in app.redaction so they can
# be imported by unit tests without dragging in FastAPI router init.
from app.redaction import sanitize_text as _sanitize_text  # noqa: E402


class DiagnosticBody(BaseModel):
    anonymize_devices: bool = False


@app.post("/api/diagnostic")
def diagnostic_report(body: DiagnosticBody):
    """Build a sanitized markdown diagnostic report for support / bug reports.

    The frontend shows this to the user in a preview before they choose to
    send it via GitHub Issue or copy it to the clipboard. Nothing leaves the
    backend unless the user clicks one of those buttons.
    """
    from app.database import get_db

    lines: list[str] = []
    lines.append(f"## Diagnose-Bericht — {time.strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("")

    # System
    lines.append("### System")
    lines.append(f"Add-on Version:   {APP_VERSION}")
    lines.append(f"Architektur:      {platform.machine()} ({platform.system()})")
    lines.append(f"Python:           {platform.python_version()}")
    lines.append("")

    # Configuration (no credentials, no host details)
    lines.append("### Konfiguration")
    lines.append(f"MQTT aktiviert:   {'ja' if settings.MQTT_DISCOVERY_ENABLED else 'nein'}")
    lines.append(f"MQTT Host:        {'konfiguriert' if settings.MQTT_HOST else 'leer'}")
    lines.append(f"MQTT Auth:        {'ja' if settings.MQTT_USER else 'nein'}")
    lines.append(f"HA Token:         {'gesetzt' if settings.HA_TOKEN else 'fehlt'}")
    license_data = _read_license_file()
    license_type = license_data.get("type", "none" if not license_data.get("key") else "hmac")
    lines.append(f"Lizenz-Typ:       {license_type}")
    lines.append("")

    # Database
    lines.append("### Datenbank")
    try:
        with get_db() as conn:
            active = conn.execute(
                "SELECT COUNT(*) FROM devices WHERE deleted_at IS NULL"
            ).fetchone()[0]
            deleted = conn.execute(
                "SELECT COUNT(*) FROM devices WHERE deleted_at IS NOT NULL"
            ).fetchone()[0]
            last_change = conn.execute(
                "SELECT MAX(updated_at) FROM devices"
            ).fetchone()[0] or "—"
        lines.append(f"Geräte (aktiv):   {active}")
        lines.append(f"Geräte (gelöscht): {deleted}")
        lines.append(f"Letzte Änderung:  {last_change}")
    except Exception as e:
        lines.append(f"Datenbank-Fehler: {e}")
    lines.append("")

    # Recent logs
    log_lines = list(_LOG_RING)[-200:]
    lines.append(f"### Letzte Logs ({len(log_lines)} Zeilen)")
    lines.extend(log_lines)

    report = "\n".join(lines)
    report = _sanitize_text(report)

    if body.anonymize_devices:
        # Replace anything that looks like a device name in log messages with Gerät-N.
        # Crude but effective for common patterns like "device 'Foo'" or "name=Foo".
        counter = {"n": 0}

        def repl(match: re.Match[str]) -> str:
            counter["n"] += 1
            return f"'Gerät-{counter['n']:03d}'"

        report = re.sub(r"'[^']{2,60}'", repl, report)

    return {"markdown": report}
