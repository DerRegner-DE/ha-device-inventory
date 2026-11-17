"""Werkzeug fuer die v3.2.0-Lizenzschluessel (nur fuer Matthias, nicht Teil des Add-ons).

    python tools/gv2_keys.py genkey <ordner>
        Erzeugt ein Ed25519-Schluesselpaar. Der GEHEIME Teil (private.txt) gehoert
        in Bitwarden und als Secret in die Cloudflare-Funktion -- nie ins Repo.
        Der oeffentliche Teil kommt nach backend/app/license_v2.py (PUBLIC_KEY_B64).

    python tools/gv2_keys.py sign <private.txt> <email> <bestellnummer>
        Erzeugt einen Schluessel von Hand (Ersatz, falls die Funktion ausfaellt).

    python tools/gv2_keys.py legacy <datei_mit_ls_schluesseln>
        Liest LS-Schluessel (eine Zeile je Schluessel oder CSV-Export) und gibt
        die SHA-256-Pruefsummen fuer backend/app/ls_legacy_keys.txt aus.

Braucht ``pip install cryptography`` (nur hier, nicht im Add-on).
"""

from __future__ import annotations

import base64
import hashlib
import json
import re
import sys
import time
from pathlib import Path

PREFIX = "GV2-"
LS_KEY_RE = re.compile(r"\b[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}\b", re.I)


def b64e(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def genkey(folder: str) -> None:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization as s

    priv = Ed25519PrivateKey.generate()
    raw_priv = priv.private_bytes(s.Encoding.Raw, s.PrivateFormat.Raw, s.NoEncryption())
    raw_pub = priv.public_key().public_bytes(s.Encoding.Raw, s.PublicFormat.Raw)
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    (out / "private.txt").write_text(b64e(raw_priv) + "\n", encoding="utf-8")
    (out / "public.txt").write_text(b64e(raw_pub) + "\n", encoding="utf-8")
    print("public:", b64e(raw_pub))
    print("private.txt geschrieben -- nach Bitwarden uebernehmen und die Datei loeschen.")


def sign(private_file: str, email: str, order: str) -> str:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    raw = base64.urlsafe_b64decode(Path(private_file).read_text().strip() + "==")
    priv = Ed25519PrivateKey.from_private_bytes(raw)
    payload = json.dumps({"p": "gv", "email": email, "order": order, "iat": int(time.time())},
                         separators=(",", ":")).encode()
    return PREFIX + b64e(payload) + "." + b64e(priv.sign(payload))


def legacy(path: str) -> list[str]:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    keys = sorted({m.group(0).upper() for m in LS_KEY_RE.finditer(text)})
    return [hashlib.sha256(k.encode()).hexdigest() for k in keys]


if __name__ == "__main__":
    cmd, *args = sys.argv[1:] or ["help"]
    if cmd == "genkey":
        genkey(args[0])
    elif cmd == "sign":
        print(sign(*args))
    elif cmd == "legacy":
        print("\n".join(legacy(args[0])))
    else:
        print(__doc__)
