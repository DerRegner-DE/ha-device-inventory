// v3.2.0 (Forum #93): eigene Inventarnummer.
//
// Gleiche Regel wie im Backend (backend/app/services/inventory.py):
// Eine Nummer gibt es nur einmal. Ausnahme Sachgesamtheit: dieselbe Nummer
// darf mehrfach vorkommen, wenn ALLE Geraete mit dieser Nummer als
// Sachgesamtheit markiert sind. Vergleich ohne Rand-Leerzeichen und ohne
// Gross-/Kleinschreibung. Die Nummer bleibt Text -- "0001" bleibt "0001".
import { db, type Device } from "../db/schema";
import { apiGet } from "../api/client";

export interface InventoryConflict {
  uuid: string;
  bezeichnung: string;
  standort_name?: string | null;
  inventarnummer?: string | null;
  sachgesamtheit?: string | null;
}

export function cleanInventarnummer(v: string | null | undefined): string {
  return (v ?? "").trim();
}

function key(v: string): string {
  return v.trim().toLowerCase();
}

/** Konflikte aus einer Geraeteliste berechnen (offline-faehig). */
export function localConflicts(
  devices: Device[],
  nummer: string,
  sachgesamtheit: boolean,
  excludeUuid?: string,
): InventoryConflict[] {
  const n = cleanInventarnummer(nummer);
  if (!n) return [];
  return devices
    .filter((d) => d.uuid !== excludeUuid && d.inventarnummer && key(d.inventarnummer) === key(n))
    .filter((d) => !(sachgesamtheit && d.sachgesamtheit === "yes"))
    .map((d) => ({
      uuid: d.uuid,
      bezeichnung: d.bezeichnung,
      standort_name: d.standort_name,
      inventarnummer: d.inventarnummer,
      sachgesamtheit: d.sachgesamtheit,
    }));
}

/** Vor dem Speichern pruefen: erst beim Server (sieht alle Geraete), ohne
 *  Verbindung gegen den lokalen Bestand. */
export async function checkInventarnummer(
  nummer: string,
  sachgesamtheit: boolean,
  excludeUuid?: string,
): Promise<InventoryConflict[]> {
  const n = cleanInventarnummer(nummer);
  if (!n) return [];
  const params = new URLSearchParams({ nummer: n, sachgesamtheit: sachgesamtheit ? "true" : "false" });
  if (excludeUuid) params.set("exclude", excludeUuid);
  const res = await apiGet<{ conflicts: InventoryConflict[] }>(`/devices/inventory-check?${params}`, 10000);
  if (res && Array.isArray(res.conflicts)) return res.conflicts;
  const all = await db.devices.toArray();
  return localConflicts(all, n, sachgesamtheit, excludeUuid);
}

/** v3.2.1 (Forum #93): hoechste vergebene Nummer der Serie + 1. Gleiche Regel
 *  wie next_number() im Backend; hier nur fuer den Fall ohne Verbindung. */
export function nextNumber(numbers: string[], current = ""): string {
  const split = (v: string) => /^([\s\S]*?)([0-9]+)$/.exec(v.trim());
  const series = new Map<string, { prefix: string; count: number; max: bigint; width: number }>();
  for (const raw of numbers) {
    const m = split(raw);
    if (!m) continue;
    const n = BigInt(m[2]);
    const s = series.get(m[1].toLowerCase());
    if (!s) {
      series.set(m[1].toLowerCase(), { prefix: m[1], count: 1, max: n, width: m[2].length });
      continue;
    }
    s.count++;
    s.width = Math.max(s.width, m[2].length);
    if (n > s.max) { s.max = n; s.prefix = m[1]; }
  }
  const cur = current.trim();
  const m = split(cur);
  const prefix = m ? m[1] : cur;
  const chosen = cur
    ? series.get(prefix.toLowerCase())
    : [...series.entries()].sort(([ka, a], [kb, b]) => b.count - a.count || (ka < kb ? -1 : 1))[0]?.[1];
  if (!chosen) return prefix + "0001";
  return chosen.prefix + String(chosen.max + BigInt(1)).padStart(chosen.width, "0");
}

/** Naechste freie Nummer: vom Server (kennt auch den Papierkorb), abgeglichen
 *  mit dem lokalen Bestand -- Geraete in der Warteschlange kennt der Server
 *  noch nicht. Ohne Verbindung nur aus dem lokalen Bestand. */
export async function suggestInventarnummer(current: string, excludeUuid?: string): Promise<string> {
  const params = new URLSearchParams({ current: cleanInventarnummer(current) });
  if (excludeUuid) params.set("exclude", excludeUuid);
  const res = await apiGet<{ nummer: string }>(`/devices/inventory-next?${params}`, 10000);
  const local = (await db.devices.toArray())
    .filter((d) => d.uuid !== excludeUuid && d.inventarnummer)
    .map((d) => d.inventarnummer as string);
  const server = res?.nummer;
  if (!server) return nextNumber(local, current);
  return local.some((n) => key(n) === key(server)) ? nextNumber([...local, server], server) : server;
}
