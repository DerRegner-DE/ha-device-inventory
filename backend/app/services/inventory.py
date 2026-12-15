"""v3.2.0 (Forum #93): eigene Inventarnummern.

Regeln:
- Die Nummer ist Text. "0001" bleibt "0001" -- wer seine Geraete mit einem
  Labeldrucker beschriftet hat, muss nicht neu bekleben.
- Eine Nummer soll nur einmal vergeben sein. Ausnahme: eine Sachgesamtheit
  (mehrere Geraete bilden zusammen ein Inventargut). Dieselbe Nummer darf
  mehrfach vorkommen, wenn ALLE Geraete mit dieser Nummer als Sachgesamtheit
  markiert sind.
- Verglichen wird ohne Leerzeichen am Rand und ohne Gross-/Kleinschreibung
  ("A-01" und "a-01" sind dieselbe Nummer). Geraete im Papierkorb zaehlen
  nicht mit.

Durchgesetzt wird die Regel im Formular (vor dem Speichern) ueber
``find_conflicts``. Der Server lehnt doppelte Nummern beim Speichern NICHT ab:
das Formular schreibt offline in eine Warteschlange, und ein abgelehnter
Eintrag bliebe dort fuer immer haengen. Was trotzdem doppelt hereinkommt
(Excel-Import, Wiederherstellen aus dem Papierkorb), meldet ``all_conflicts``.
"""

from __future__ import annotations

import re
from typing import Any


def clean_inventarnummer(value: Any) -> str | None:
    """Leerzeichen am Rand weg, leer -> None. Fuehrende Nullen bleiben."""
    if value is None:
        return None
    if isinstance(value, float) and value.is_integer():
        # Excel liefert eine als Zahl formatierte Zelle als 1.0 -- dann
        # wenigstens "1" statt "1.0". Die Nullen hat Excel da schon verworfen.
        value = int(value)
    s = str(value).strip()
    return s or None


def _key(nummer: str) -> str:
    return nummer.strip().lower()


def find_conflicts(
    conn,
    nummer: str | None,
    sachgesamtheit: bool,
    exclude_uuid: str | None = None,
) -> list[dict[str, Any]]:
    """Geraete, mit denen ``nummer`` kollidieren wuerde.

    Kein Konflikt, wenn das eigene Geraet UND das andere als Sachgesamtheit
    markiert sind.
    """
    nummer = clean_inventarnummer(nummer)
    if not nummer:
        return []
    rows = conn.execute(
        "SELECT uuid, bezeichnung, standort_name, inventarnummer, sachgesamtheit "
        "FROM devices WHERE deleted_at IS NULL AND inventarnummer IS NOT NULL "
        "AND lower(trim(inventarnummer)) = ? AND uuid != ?",
        (_key(nummer), exclude_uuid or ""),
    ).fetchall()
    out = []
    for r in rows:
        other_sg = (r["sachgesamtheit"] or "") == "yes"
        if sachgesamtheit and other_sg:
            continue
        out.append({
            "uuid": r["uuid"],
            "bezeichnung": r["bezeichnung"],
            "standort_name": r["standort_name"],
            "inventarnummer": r["inventarnummer"],
            "sachgesamtheit": r["sachgesamtheit"],
        })
    return out


# Nummer = beliebiger Text + Ziffern am Ende: "0041", "EDV-2024-00017".
_SERIES_RE = re.compile(r"^(.*?)([0-9]+)$", re.DOTALL)
_DEFAULT_WIDTH = 4  # erste Nummer einer Serie: 0001


def next_number(numbers: list[str], current: str | None = None) -> str:
    """Hoechste vergebene Nummer der Serie + 1, Stellenzahl bleibt (0041 -> 0042).

    Serie = der Text vor den Ziffern am Ende. Steht schon etwas im Feld
    (``current``), gilt dessen Serie, sonst die haeufigste im Bestand. Luecken
    werden nicht aufgefuellt: Das alte Etikett kann noch irgendwo kleben.
    """
    series: dict[str, dict[str, Any]] = {}
    for raw in numbers:
        m = _SERIES_RE.match(raw.strip())
        if not m:
            continue
        s = series.setdefault(m[1].lower(), {"prefix": m[1], "count": 0, "max": -1, "width": 0})
        s["count"] += 1
        s["width"] = max(s["width"], len(m[2]))
        if int(m[2]) > s["max"]:
            s["max"], s["prefix"] = int(m[2]), m[1]

    current = (current or "").strip()
    if current:
        m = _SERIES_RE.match(current)
        prefix = m[1] if m else current
        chosen = series.get(prefix.lower())
    else:
        prefix = ""
        chosen = min(series.values(), key=lambda s: (-s["count"], s["prefix"].lower()), default=None)
    if chosen is None:
        return prefix + "1".zfill(_DEFAULT_WIDTH)
    return chosen["prefix"] + str(chosen["max"] + 1).zfill(chosen["width"])


def suggest_next(conn, current: str | None = None, exclude_uuid: str | None = None) -> str:
    """v3.2.1 (Forum #93): naechste freie Nummer. Geraete im Papierkorb zaehlen
    hier mit -- sonst waere die Nummer nach dem Wiederherstellen doppelt."""
    rows = conn.execute(
        "SELECT inventarnummer FROM devices WHERE inventarnummer IS NOT NULL AND uuid != ?",
        (exclude_uuid or "",),
    ).fetchall()
    return next_number([r["inventarnummer"] for r in rows], current)


def all_conflicts(conn) -> list[dict[str, Any]]:
    """Alle Nummern, die gegen die Regel mehrfach vergeben sind.

    Eine Gruppe ist in Ordnung, wenn sie nur ein Geraet hat oder alle Geraete
    als Sachgesamtheit markiert sind.
    """
    rows = conn.execute(
        "SELECT uuid, bezeichnung, inventarnummer, sachgesamtheit FROM devices "
        "WHERE deleted_at IS NULL AND inventarnummer IS NOT NULL "
        "AND trim(inventarnummer) != '' ORDER BY inventarnummer, bezeichnung"
    ).fetchall()
    groups: dict[str, list[Any]] = {}
    for r in rows:
        groups.setdefault(_key(r["inventarnummer"]), []).append(r)
    out = []
    for members in groups.values():
        if len(members) < 2:
            continue
        if all((m["sachgesamtheit"] or "") == "yes" for m in members):
            continue
        out.append({
            "inventarnummer": members[0]["inventarnummer"].strip(),
            "devices": [
                {"uuid": m["uuid"], "bezeichnung": m["bezeichnung"],
                 "sachgesamtheit": m["sachgesamtheit"]}
                for m in members
            ],
        })
    return out
