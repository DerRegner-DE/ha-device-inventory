"""v3.2.0: Lizenz ohne Lemon Squeezy (LS stellt den Betrieb zum 31.03.2027 ein).

- Ed25519-Pruefung in reinem Python stimmt mit RFC 8032 und mit ``cryptography`` ueberein.
- GV2-Schluessel und bekannte LS-Bestandsschluessel werden offline freigeschaltet.
- Mitzaehlen ist nachsichtig: nicht erreichbar -> frei, nur 409 "limit" sperrt.
"""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def test_rfc8032_vector_1():
    from app.license_v2 import ed25519_verify

    pub = bytes.fromhex("d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
    sig = bytes.fromhex(
        "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555"
        "fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
    assert ed25519_verify(pub, b"", sig)
    assert not ed25519_verify(pub, b"x", sig)
    assert not ed25519_verify(pub, b"", sig[:-1] + bytes([sig[-1] ^ 1]))


cryptography = pytest.importorskip("cryptography")


def _b64e(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


@pytest.fixture
def keypair():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization as s

    priv = Ed25519PrivateKey.generate()
    pub = priv.public_key().public_bytes(s.Encoding.Raw, s.PublicFormat.Raw)
    return priv, _b64e(pub)


def _make_key(priv, **payload) -> str:
    raw = json.dumps({"p": "gv", "email": "kunde@example.com", "order": "S-1", **payload},
                     separators=(",", ":")).encode()
    return "GV2-" + _b64e(raw) + "." + _b64e(priv.sign(raw))


def test_v2_key_roundtrip_matches_cryptography(keypair):
    from app.license_v2 import verify_v2

    priv, pub = keypair
    key = _make_key(priv)
    assert verify_v2(key, pub)["email"] == "kunde@example.com"
    # Manipulierte Nutzlast (andere Mail) faellt durch.
    body, sig = key[4:].split(".")
    forged_payload = _b64e(json.dumps({"p": "gv", "email": "dieb@example.com", "order": "S-1"},
                                      separators=(",", ":")).encode())
    assert verify_v2(f"GV2-{forged_payload}.{sig}", pub) is None
    assert verify_v2(_make_key(priv, p="anderes_produkt"), pub) is None
    assert verify_v2(key, "") is None  # ohne hinterlegten Pruefschluessel nie gueltig


def test_legacy_ls_key_by_hash(monkeypatch):
    import hashlib
    from app import license_v2

    k = "d924bcaa-0613-4c32-9727-72eb867fd32e"  # Kleinschreibung/Leerzeichen egal
    monkeypatch.setattr(license_v2, "_legacy_cache",
                        {hashlib.sha256(k.upper().encode()).hexdigest()})
    assert license_v2.is_legacy_ls_key(f"  {k} ")
    assert license_v2.offline_license(k)["source"] == "ls_legacy"
    assert license_v2.offline_license("00000000-0000-0000-0000-000000000000") is None


def test_shipped_legacy_file_is_valid():
    from app import license_v2

    license_v2._legacy_cache = None
    hashes = license_v2.legacy_hashes()
    assert hashes, "ls_legacy_keys.txt fehlt oder ist leer"
    assert all(len(h) == 64 and all(c in "0123456789abcdef" for c in h) for h in hashes)


# ----- Endpunkte -----------------------------------------------------------------

@pytest.fixture
def client(tmp_path, monkeypatch, keypair):
    from app.config import settings

    monkeypatch.setattr(settings, "DB_PATH", tmp_path / "test.db")
    from app import main, license_v2

    monkeypatch.setattr(main, "LICENSE_FILE", tmp_path / "license.json")
    monkeypatch.setattr(license_v2, "PUBLIC_KEY_B64", keypair[1])

    def no_ls(*a, **kw):
        raise AssertionError("Lemon Squeezy darf fuer Offline-Schluessel nicht gefragt werden")

    monkeypatch.setattr(main.aiohttp, "ClientSession", no_ls)
    from fastapi.testclient import TestClient

    return TestClient(main.app), main, license_v2


def _service(monkeypatch, license_v2, answer):
    calls = []

    async def fake(key, instance_id, session=None):
        calls.append(instance_id)
        return answer

    monkeypatch.setattr(license_v2, "register_activation", fake)
    return calls


def test_activate_v2_key_offline_and_validate_without_network(client, keypair, monkeypatch):
    c, main, license_v2 = client
    calls = _service(monkeypatch, license_v2, (True, "unreachable"))  # fail-open
    key = _make_key(keypair[0])

    r = c.post("/api/license/ls-activate", json={"key": key}).json()
    assert r["valid"] and r["tier"] == "pro" and r["email"] == "kunde@example.com"
    assert len(calls) == 1 and r["instance_id"] == calls[0]

    stored = json.loads(main.LICENSE_FILE.read_text())
    assert stored["type"] == "gv2" and stored["activation_check"] == "unreachable"

    v = c.post("/api/license/ls-validate", json={"key": key}).json()
    assert v["valid"] and v["instance_id"] == calls[0]
    # Erneutes Aktivieren desselben Schluessels behaelt die Instanz.
    c.post("/api/license/ls-activate", json={"key": key})
    assert calls[1] == calls[0]


def test_activate_rejected_only_on_explicit_limit(client, keypair, monkeypatch):
    c, main, license_v2 = client
    _service(monkeypatch, license_v2, (False, "limit"))
    r = c.post("/api/license/ls-activate", json={"key": _make_key(keypair[0])}).json()
    assert not r["valid"] and "limit" in r["error"].lower()
    assert not main.LICENSE_FILE.exists()


def test_existing_ls_install_switches_to_offline(client, monkeypatch):
    """Bestandskunde: license.json aus 3.1.1 mit LS-Schluessel -> Pro ohne LS-Aufruf."""
    import hashlib
    c, main, license_v2 = client
    k = "85A2AFDC-5ED9-4FEC-9017-3F0CFF806DB3"
    monkeypatch.setattr(license_v2, "_legacy_cache", {hashlib.sha256(k.encode()).hexdigest()})
    main.LICENSE_FILE.write_text(json.dumps({"key": k, "type": "ls", "instance_id": "ls-inst-1",
                                             "cached_validation": {"valid": True}}))
    v = c.post("/api/license/ls-validate", json={"key": k}).json()
    assert v["valid"] and v["source"] == "ls_legacy" and v["instance_id"] == "ls-inst-1"
    assert json.loads(main.LICENSE_FILE.read_text())["type"] == "ls_legacy"


def test_deactivate_offline_key_clears_locally(client, keypair, monkeypatch):
    c, main, license_v2 = client
    _service(monkeypatch, license_v2, (True, "http_200"))
    released = []

    async def fake_release(key, instance_id):
        released.append(instance_id)

    monkeypatch.setattr(license_v2, "release_activation", fake_release)
    key = _make_key(keypair[0])
    inst = c.post("/api/license/ls-activate", json={"key": key}).json()["instance_id"]
    assert c.post("/api/license/ls-deactivate", json={"key": key}).json() == {"deactivated": True}
    assert released == [inst]
    assert json.loads(main.LICENSE_FILE.read_text()) == {}


def test_register_activation_fail_open_on_unreachable(monkeypatch):
    import asyncio
    from app import license_v2

    monkeypatch.setattr(license_v2, "LICENSE_SERVICE_URL", "http://127.0.0.1:9")  # nichts lauscht
    assert asyncio.run(license_v2.register_activation("GV2-x.y", "inst")) == (True, "unreachable")
