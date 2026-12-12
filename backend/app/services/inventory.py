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
