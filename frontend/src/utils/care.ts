/**
 * v3.2.0 (Roadmap Nr. 9 und Nr. 26): Pflegestand.
 *
 * Drei Dinge an einer Stelle, damit Liste, Detailseite und Startseite gleich
 * rechnen:
 *   - welche Angaben einem Geraet noch fehlen (Vollstaendigkeit),
 *   - die Marker "geprueft" und "im Fokus behalten" setzen,
 *   - Haekchen nachreichen, die bis 3.1.1 nur im Browser gespeichert waren.
 */
import { db, type Device } from "../db/schema";
import { apiPut } from "../api/client";
import { getApiBase } from "./navigate";

export type MissingKey =
  | "standort"
  | "hersteller"
  | "modell"
  | "seriennummer"
  | "anschaffungsdatum"
  | "ohne_ha"
  | "fest_verbaut"
  | "schalter_gebrueckt";

/** Reihenfolge = Reihenfolge der Anzeige. */
export const MISSING_KEYS: MissingKey[] = [
  "standort", "hersteller", "modell", "seriennummer", "anschaffungsdatum",
  "ohne_ha", "fest_verbaut", "schalter_gebrueckt",
];

/** Uebergabe-Angaben sind Pro -- ohne Lizenz nicht bemaengeln, was man nicht
 * eintragen kann. */
const HANDOVER_KEYS = new Set<MissingKey>(["ohne_ha", "fest_verbaut", "schalter_gebrueckt"]);

/** Nur bei diesen Typen ist die Frage nach dem Wandschalter sinnvoll. */
export const SWITCH_TYPES = new Set(["Lichtschalter", "Leuchtmittel", "Aktor/Relais", "Schalter/Taster"]);

const empty = (v: unknown) => v === undefined || v === null || String(v).trim() === "";

export function isMissing(d: Device, key: MissingKey): boolean {
  switch (key) {
    case "standort":
      return empty(d.standort_area_id) && empty(d.standort_name);
    case "schalter_gebrueckt":
      return SWITCH_TYPES.has(d.typ) && empty(d.schalter_gebrueckt);
    default:
      return empty((d as any)[key]);
  }
}

export function missingFields(d: Device, pro: boolean): MissingKey[] {
  return MISSING_KEYS.filter((k) => (pro || !HANDOVER_KEYS.has(k)) && isMissing(d, k));
}

export const missingLabelKey = (k: MissingKey) => `care.missing.${k}`;

export interface CareStats {
  total: number;
  reviewed: number;
  focus: number;
  /** Fehlende Angaben, gezaehlt nur unter den noch nicht geprueften Geraeten:
   * "geprueft" heisst, der Nutzer hat das Geraet abgehakt, so wie es ist. */
  missing: { key: MissingKey; count: number }[];
}

export function careStats(devices: Device[], pro: boolean): CareStats {
  const counts = new Map<MissingKey, number>();
  let reviewed = 0;
  let focus = 0;
  for (const d of devices) {
    if (d.focus === 1) focus++;
    if (d.reviewed === 1) { reviewed++; continue; }
    for (const k of missingFields(d, pro)) counts.set(k, (counts.get(k) ?? 0) + 1);
  }
  return {
    total: devices.length,
    reviewed,
    focus,
    missing: MISSING_KEYS.filter((k) => counts.has(k)).map((k) => ({ key: k, count: counts.get(k)! })),
  };
}

/** Marker an einem Geraet setzen: sofort lokal, dann am Server (offline in
 * die Warteschlange). */
export async function setCareFlag(uuid: string, flag: "reviewed" | "focus", value: boolean): Promise<void> {
  const v = value ? 1 : 0;
  await db.devices.update(uuid, { [flag]: v } as Partial<Device>);
  try {
    await apiPut(`/devices/${uuid}`, { [flag]: v }, "device", uuid);
  } catch { /* liegt in der Warteschlange */ }
}

/** Marker fuer viele Geraete. Liefert false, wenn der Server nicht
 * angenommen hat -- dann wird lokal nichts geaendert. */
export async function setCareFlagBulk(uuids: string[], flag: "reviewed" | "focus", value: boolean): Promise<boolean> {
  if (uuids.length === 0) return true;
  try {
    const res = await fetch(`${getApiBase()}/devices/bulk/flags`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ uuids, [flag]: value }),
      signal: AbortSignal.timeout(30000),
    });
    if (!res.ok) return false;
  } catch {
    return false;
  }
  await db.devices.where("uuid").anyOf(uuids).modify((d: any) => { d[flag] = value ? 1 : 0; });
  return true;
}

const REVIEWED_PUSHED_KEY = "gv_reviewed_pushed_v1";

/**
 * Bis 3.1.1 kannte die API das Feld ``reviewed`` nicht: das gruene Haekchen
 * stand nur in der lokalen Datenbank dieses Browsers. Einmal je Browser
 * werden die vorhandenen Haekchen an den Server gereicht -- VOR dem ersten
 * Abgleich, weil der sonst Geraete mit neuerem Serverstand (ohne Haekchen)
 * ueberschreibt.
 */
export async function pushLocalReviewedOnce(): Promise<void> {
  try {
    if (localStorage.getItem(REVIEWED_PUSHED_KEY)) return;
    const marked = (await db.devices.toArray()).filter((d) => d.reviewed === 1).map((d) => d.uuid);
    if (marked.length > 0) {
      const res = await fetch(`${getApiBase()}/devices/bulk/flags`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ uuids: marked, reviewed: true }),
        signal: AbortSignal.timeout(30000),
      });
      if (!res.ok) return; // beim naechsten Abgleich erneut versuchen
    }
    localStorage.setItem(REVIEWED_PUSHED_KEY, "1");
  } catch {
    /* offline: spaeter erneut */
  }
}
