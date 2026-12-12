import { useState, useEffect } from "preact/hooks";
import { liveQuery } from "dexie";
import { db, type Device } from "../db/schema";
import { isMissing, missingFields, type MissingKey } from "../utils/care";

export type CareFilter = "unreviewed" | "reviewed" | "focus";
export type FestFilter = "yes" | "no" | "unknown";

export type WarrantyStatus = "ok" | "warning" | "expired" | "none";

function warrantyBucket(garantieBis: string | undefined | null): WarrantyStatus {
  if (!garantieBis) return "none";
  try {
    const days = Math.ceil(
      (new Date(garantieBis).getTime() - Date.now()) / 86400000
    );
    if (isNaN(days)) return "none";
    if (days < 0) return "expired";
    if (days < 30) return "warning";
    return "ok";
  } catch {
    return "none";
  }
}

export type SortKey =
  | "updated_desc"  // default, newest edit first
  | "bezeichnung_asc"
  | "bezeichnung_desc"
  | "typ_asc"
  | "hersteller_asc"
  | "standort_asc"
  | "inventarnummer_asc"  // v3.2.0 (Forum #93)
  | "warranty_soonest";  // v2.5.0 forum request

export function useDevices(
  filter?: {
    typ?: string;
    integration?: string;
    hersteller?: string;
    standort_area_id?: string;
    netzwerk?: string;
    stromversorgung?: string;
    warranty?: WarrantyStatus;
    search?: string;
    sort?: SortKey;
    /** v2.6.0 (Forum): hide rows whose ``parent_uuid`` is set, so multi-channel
     * Shelly/Tuya groups collapse to the parent only. Children remain reachable
     * via the parent's detail page. */
    parentsOnly?: boolean;
    /** v3.2.0 (Roadmap Nr. 9): Pflegestand. */
    care?: CareFilter;
    /** v3.2.0 (Roadmap Nr. 26): fest verbaut ja / nein / unbekannt. */
    festVerbaut?: FestFilter;
    /** v3.2.0: nur Geraete, denen diese Angabe fehlt ("any" = irgendeine). */
    missing?: MissingKey | "any";
    /** Uebergabe-Angaben zaehlen nur mit Pro als fehlend. */
    pro?: boolean;
  }
) {
  const [devices, setDevices] = useState<Device[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const subscription = liveQuery(async () => {
      let collection = db.devices.toCollection();

      if (filter?.typ) {
        collection = db.devices.where("typ").equals(filter.typ);
      } else if (filter?.integration) {
        collection = db.devices.where("integration").equals(filter.integration);
      } else if (filter?.standort_area_id) {
        collection = db.devices
          .where("standort_area_id")
          .equals(filter.standort_area_id);
      } else if (filter?.netzwerk) {
        collection = db.devices.where("netzwerk").equals(filter.netzwerk);
      }

      let result = await collection.toArray();

      if (filter?.netzwerk && filter?.typ) {
        // typ already applied as primary index; filter netzwerk here
        result = result.filter((d) => d.netzwerk === filter.netzwerk);
      }
      if (filter?.stromversorgung) {
        result = result.filter((d) => d.stromversorgung === filter.stromversorgung);
      }
      // v2.5.3: Bug 5 — apply integration/hersteller as post-filters so they
      // compose with the other picked indexes.
      if (filter?.integration) {
        result = result.filter((d) => d.integration === filter.integration);
      }
      if (filter?.hersteller) {
        result = result.filter((d) => d.hersteller === filter.hersteller);
      }
      if (filter?.standort_area_id) {
        result = result.filter((d) => d.standort_area_id === filter.standort_area_id);
      }
      if (filter?.warranty) {
        result = result.filter((d) => warrantyBucket(d.garantie_bis) === filter.warranty);
      }
      if (filter?.parentsOnly) {
        // v2.6.4: parent_uuid is set both for hardware multi-channel devices
        // (Shelly 2PM channels, Bosch SHC sub-sensors — these *should* hide
        // when "main devices only" is on) and for routing-hub children
        // (everything paired through Zigbee2MQTT, ZHA, Z-Wave, Matter — these
        // are independent hardware that just happen to be wired through a
        // bridge). Hiding the latter makes the list collapse to bridges only,
        // which is the opposite of what users expect. Routing-integration
        // children are treated as main devices.
        const ROUTING_INTEGRATIONS = new Set(["mqtt", "zha", "zwave_js", "matter"]);
        result = result.filter(
          (d) => !d.parent_uuid || (d.integration && ROUTING_INTEGRATIONS.has(d.integration)),
        );
      }

      if (filter?.care === "reviewed") result = result.filter((d) => d.reviewed === 1);
      else if (filter?.care === "unreviewed") result = result.filter((d) => d.reviewed !== 1);
      else if (filter?.care === "focus") result = result.filter((d) => d.focus === 1);
      if (filter?.festVerbaut) {
        const want = filter.festVerbaut;
        result = result.filter((d) =>
          want === "unknown" ? !d.fest_verbaut : d.fest_verbaut === want,
        );
      }
      if (filter?.missing) {
        const key = filter.missing;
        const pro = !!filter.pro;
        result = result.filter((d) =>
          key === "any" ? missingFields(d, pro).length > 0 : isMissing(d, key),
        );
      }

      if (filter?.search) {
        const q = filter.search.toLowerCase();
        result = result.filter(
          (d) =>
            d.bezeichnung.toLowerCase().includes(q) ||
            (d.modell && d.modell.toLowerCase().includes(q)) ||
            (d.hersteller && d.hersteller.toLowerCase().includes(q)) ||
            (d.standort_name && d.standort_name.toLowerCase().includes(q)) ||
            (d.mac_adresse && d.mac_adresse.toLowerCase().includes(q)) ||
            (d.ip_adresse && d.ip_adresse.toLowerCase().includes(q)) ||
            (d.seriennummer && d.seriennummer.toLowerCase().includes(q)) ||
            (d.integration && d.integration.toLowerCase().includes(q)) ||
            (d.funktion && d.funktion.toLowerCase().includes(q)) ||
            (d.typ && d.typ.toLowerCase().includes(q)) ||
            (d.inventarnummer && d.inventarnummer.toLowerCase().includes(q))
        );
      }

      const sortKey: SortKey = filter?.sort || "updated_desc";
      const str = (v: unknown) => (v == null ? "" : String(v)).toLowerCase();
      // v3.2.0: Kopie sortieren. Dexie 4 liefert aus seinem Abfrage-Cache
      // dasselbe Array erneut; in-place sortiert bekam setDevices() dieselbe
      // Referenz, Preact zeichnete nicht neu, und die Liste zeigte beim
      // Umschalten der Sortierung jeweils die vorherige Reihenfolge.
      return [...result].sort((a, b) => {
        switch (sortKey) {
          case "bezeichnung_asc":
            return str(a.bezeichnung).localeCompare(str(b.bezeichnung));
          case "bezeichnung_desc":
            return str(b.bezeichnung).localeCompare(str(a.bezeichnung));
          case "typ_asc":
            return str(a.typ).localeCompare(str(b.typ))
              || str(a.bezeichnung).localeCompare(str(b.bezeichnung));
          case "hersteller_asc":
            return str(a.hersteller).localeCompare(str(b.hersteller))
              || str(a.bezeichnung).localeCompare(str(b.bezeichnung));
          case "standort_asc": {
            // v3.2.0 (Roadmap Nr. 26): die Liste zeigt hier Raum-Ueberschriften.
            // Geraete ohne Raum stehen am Ende statt am Anfang.
            const ar = str(a.standort_name), br = str(b.standort_name);
            if (!ar !== !br) return ar ? -1 : 1;
            return ar.localeCompare(br) || str(a.bezeichnung).localeCompare(str(b.bezeichnung));
          }
          case "inventarnummer_asc": {
            // v3.2.0: "0002" vor "0010" vor "A-01"; Geraete ohne Nummer ans Ende.
            const an = (a.inventarnummer || "").trim();
            const bn = (b.inventarnummer || "").trim();
            if (!an && !bn) return str(a.bezeichnung).localeCompare(str(b.bezeichnung));
            if (!an) return 1;
            if (!bn) return -1;
            return an.localeCompare(bn, undefined, { numeric: true, sensitivity: "base" })
              || str(a.bezeichnung).localeCompare(str(b.bezeichnung));
          }
          case "warranty_soonest": {
            // "soonest expiring first"; devices without a warranty date sink to the bottom.
            const ad = a.garantie_bis ? new Date(a.garantie_bis).getTime() : Infinity;
            const bd = b.garantie_bis ? new Date(b.garantie_bis).getTime() : Infinity;
            return ad - bd;
          }
          case "updated_desc":
          default:
            return new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime();
        }
      });
    }).subscribe({
      next: (result) => {
        setDevices(result);
        setLoading(false);
      },
      error: (err) => {
        console.error("useDevices error:", err);
        setLoading(false);
      },
    });

    return () => subscription.unsubscribe();
  }, [
    filter?.typ,
    filter?.integration,
    filter?.hersteller,
    filter?.standort_area_id,
    filter?.netzwerk,
    filter?.stromversorgung,
    filter?.warranty,
    filter?.search,
    filter?.sort,
    filter?.parentsOnly,
    filter?.care,
    filter?.festVerbaut,
    filter?.missing,
    filter?.pro,
  ]);

  return { devices, loading };
}

export function useDevice(uuid: string | undefined) {
  const [device, setDevice] = useState<Device | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!uuid) {
      setDevice(null);
      setLoading(false);
      return;
    }

    const subscription = liveQuery(() => db.devices.get(uuid)).subscribe({
      next: (result) => {
        setDevice(result ?? null);
        setLoading(false);
      },
      error: (err) => {
        console.error("useDevice error:", err);
        setLoading(false);
      },
    });

    return () => subscription.unsubscribe();
  }, [uuid]);

  return { device, loading };
}

export function useDeviceCount() {
  const [count, setCount] = useState(0);

  useEffect(() => {
    const subscription = liveQuery(() => db.devices.count()).subscribe({
      next: setCount,
      error: (err) => console.error("useDeviceCount error:", err),
    });

    return () => subscription.unsubscribe();
  }, []);

  return count;
}
