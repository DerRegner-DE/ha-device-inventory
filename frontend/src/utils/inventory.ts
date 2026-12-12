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
