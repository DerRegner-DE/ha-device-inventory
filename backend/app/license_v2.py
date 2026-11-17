"""v3.2.0: Lizenzpruefung ohne Lemon Squeezy.

Lemon Squeezy stellt den Betrieb zum 31.03.2027 ein (Mail 16.11.2026). Bis
3.1.1 fragte das Add-on bei jeder Freischaltung die LS-License-API -- nach dem
Abschalten liesse sich kein Schluessel mehr freischalten. Ab 3.2.0:

1. **Neue Schluessel (``GV2-...``)** werden beim Kauf von einer Cloudflare-
   Funktion mit einem geheimen Ed25519-Schluessel signiert. Im Add-on steckt
   nur der oeffentliche Teil; die Pruefung laeuft offline. Wer den (offenen)
   Code liest, kann trotzdem keinen Schluessel erzeugen -- anders als beim
   alten HMAC-Weg, dessen Pruefwert im Repo steht.
2. **Bestandsschluessel von Lemon Squeezy** gelten weiter: das Add-on bringt
   die SHA-256-Pruefsummen aller ausgegebenen LS-Schluessel mit
   (``ls_legacy_keys.txt``). Kein Aufruf bei Lemon Squeezy mehr.
3. **Installationslimit** (3 je Schluessel) wird *nachsichtig* gezaehlt: bei
   der Freischaltung meldet sich das Add-on einmal beim Lizenzdienst. Ist der
   nicht erreichbar, wird trotzdem freigeschaltet -- ein zahlender Kunde steht
   nie ohne Pro da. Nur eine ausdrueckliche Antwort "Limit erreicht" sperrt.

Ed25519-Pruefung nach RFC 8032 (Referenzimplementierung), bewusst ohne
``cryptography``/``PyNaCl``: keine neue Abhaengigkeit, die auf armv7 fehlen
koennte. Eine Pruefung dauert Millisekunden und passiert selten.
"""

from __future__ import annotations

import base64
import hashlib
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

KEY_PREFIX = "GV2-"
PRODUCT_CODE = "gv"

# Oeffentlicher Pruefschluessel (32 Byte, base64url). Der geheime Gegenpart
# liegt nur in der Cloudflare-Funktion und in Bitwarden.
# Erzeugt 17.11.2026 mit tools/gv2_keys.py genkey. Wechsel nur mit neuem
# Add-on-Release -- alle bis dahin ausgegebenen GV2-Schluessel wuerden ungueltig.
PUBLIC_KEY_B64 = "HYwik8Bpk03uatZcBC8zh81MJlev1gyq3VdCHmUit3E"

# Lizenzdienst fuer das nachsichtige Mitzaehlen (Cloudflare-Funktion).
# Eigenes Pages-Projekt, bewusst getrennt von derregner.info (Entscheidung 17.11.2026).
LICENSE_SERVICE_URL = "https://geraeteverwaltung-lizenz.pages.dev/api/lizenz"
ACTIVATION_LIMIT = 3

ALL_PRO_FEATURES = [
    "unlimited_devices", "multilingual", "excel",
    "ha_sync", "camera", "barcode",
]

_LEGACY_FILE = Path(__file__).with_name("ls_legacy_keys.txt")

# ----- Ed25519 verify (RFC 8032, Abschnitt 6) ---------------------------------

_P = 2 ** 255 - 19
_D = -121665 * pow(121666, _P - 2, _P) % _P
_Q = 2 ** 252 + 27742317777372353535851937790883648493
_SQRT_M1 = pow(2, (_P - 1) // 4, _P)


def _add(P, Q):
    A = (P[1] - P[0]) * (Q[1] - Q[0]) % _P
    B = (P[1] + P[0]) * (Q[1] + Q[0]) % _P
    C = 2 * P[3] * Q[3] * _D % _P
    D = 2 * P[2] * Q[2] % _P
    E, F, G, H = B - A, D - C, D + C, B + A
    return (E * F % _P, G * H % _P, F * G % _P, E * H % _P)


def _mul(s, P):
    Q = (0, 1, 1, 0)
    while s > 0:
        if s & 1:
            Q = _add(Q, P)
        P = _add(P, P)
        s >>= 1
    return Q


def _equal(P, Q):
    return (P[0] * Q[2] - Q[0] * P[2]) % _P == 0 and (P[1] * Q[2] - Q[1] * P[2]) % _P == 0


def _recover_x(y, sign):
    if y >= _P:
        return None
    x2 = (y * y - 1) * pow(_D * y * y + 1, _P - 2, _P)
    if x2 == 0:
        return None if sign else 0
    x = pow(x2, (_P + 3) // 8, _P)
    if (x * x - x2) % _P != 0:
        x = x * _SQRT_M1 % _P
    if (x * x - x2) % _P != 0:
        return None
    if (x & 1) != sign:
        x = _P - x
    return x


_GY = 4 * pow(5, _P - 2, _P) % _P
_GX = _recover_x(_GY, 0)
_G = (_GX, _GY, 1, _GX * _GY % _P)


def _decompress(s: bytes):
    if len(s) != 32:
        return None
    y = int.from_bytes(s, "little")
    sign = y >> 255
    y &= (1 << 255) - 1
    x = _recover_x(y, sign)
    if x is None:
        return None
    return (x, y, 1, x * y % _P)


def ed25519_verify(public: bytes, msg: bytes, signature: bytes) -> bool:
    if len(public) != 32 or len(signature) != 64:
        return False
    A = _decompress(public)
    R = _decompress(signature[:32])
    if A is None or R is None:
        return False
    s = int.from_bytes(signature[32:], "little")
    if s >= _Q:
        return False
    h = int.from_bytes(hashlib.sha512(signature[:32] + public + msg).digest(), "little") % _Q
    return _equal(_mul(s, _G), _add(R, _mul(h, A)))


# ----- Schluessel ---------------------------------------------------------------

def _b64d(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def key_id(key: str) -> str:
    """Kennung fuer den Lizenzdienst -- der Schluessel selbst verlaesst das Add-on nicht."""
    return hashlib.sha256(normalize(key).encode("utf-8")).hexdigest()


def normalize(key: str) -> str:
    key = (key or "").strip()
    return key if key.startswith(KEY_PREFIX) else key.upper()


def is_v2_key(key: str) -> bool:
    return (key or "").strip().startswith(KEY_PREFIX)


def verify_v2(key: str, public_b64: str | None = None) -> dict | None:
    """Payload eines gueltigen GV2-Schluessels oder None."""
    public_b64 = PUBLIC_KEY_B64 if public_b64 is None else public_b64
    if not public_b64 or not is_v2_key(key):
        return None
    try:
        body = key.strip()[len(KEY_PREFIX):]
        payload_b64, sig_b64 = body.split(".", 1)
        payload_raw = _b64d(payload_b64)
        if not ed25519_verify(_b64d(public_b64), payload_raw, _b64d(sig_b64)):
            return None
        payload = json.loads(payload_raw)
    except Exception:
        return None
    if payload.get("p") != PRODUCT_CODE:
        return None
    return payload


_legacy_cache: set[str] | None = None


def legacy_hashes() -> set[str]:
    global _legacy_cache
    if _legacy_cache is None:
        try:
            lines = _LEGACY_FILE.read_text(encoding="utf-8").splitlines()
        except OSError:
            lines = []
        _legacy_cache = {
            ln.strip().lower() for ln in lines
            if ln.strip() and not ln.lstrip().startswith("#")
        }
    return _legacy_cache


def is_legacy_ls_key(key: str) -> bool:
    return key_id(key) in legacy_hashes()


def offline_license(key: str) -> dict | None:
    """Pro-Lizenz ohne Netz: GV2-Signatur oder bekannter LS-Bestandsschluessel."""
    payload = verify_v2(key)
    if payload is not None:
        return {
            "valid": True, "tier": "pro", "email": payload.get("email", ""),
            "features": ALL_PRO_FEATURES, "key_status": "active", "source": "gv2",
            "order": payload.get("order"),
        }
    if is_legacy_ls_key(key):
        return {
            "valid": True, "tier": "pro", "email": "",
            "features": ALL_PRO_FEATURES, "key_status": "active", "source": "ls_legacy",
        }
    return None


# ----- nachsichtiges Mitzaehlen ------------------------------------------------

async def register_activation(key: str, instance_id: str, session=None) -> tuple[bool, str]:
    """Meldet die Freischaltung beim Lizenzdienst.

    Rueckgabe ``(erlaubt, grund)``. Gesperrt wird NUR, wenn der Dienst
    ausdruecklich mit 409 "limit" antwortet. Jeder andere Fall (nicht
    erreichbar, Timeout, 5xx, kaputte Antwort) gibt frei.
    """
    import aiohttp

    own = session is None
    session = session or aiohttp.ClientSession()
    try:
        async with session.post(
            f"{LICENSE_SERVICE_URL}/activate",
            json={"key_id": key_id(key), "instance_id": instance_id},
            timeout=aiohttp.ClientTimeout(total=6),
        ) as resp:
            if resp.status == 409:
                try:
                    data = await resp.json()
                except Exception:
                    data = {}
                if data.get("error") == "limit":
                    return False, "limit"
            return True, f"http_{resp.status}"
    except Exception as e:  # fail-open
        logger.info("Lizenzdienst nicht erreichbar (%s) -- Freischaltung trotzdem erlaubt", type(e).__name__)
        return True, "unreachable"
    finally:
        if own:
            await session.close()


async def release_activation(key: str, instance_id: str) -> None:
    """Gibt den Platz beim Lizenzdienst frei. Fehler werden ignoriert."""
    import aiohttp

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{LICENSE_SERVICE_URL}/deactivate",
                json={"key_id": key_id(key), "instance_id": instance_id},
                timeout=aiohttp.ClientTimeout(total=6),
            ):
                pass
    except Exception:
        pass
