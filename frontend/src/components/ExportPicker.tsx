import { useState, useEffect, useMemo } from "preact/hooks";
import { apiGet, apiPost } from "../api/client";
import { t } from "../i18n";
import { getApiBase } from "../utils/navigate";
import { downloadFile } from "../utils/download";

/** Canonical list of exportable fields, same names as DB columns.
 *  Order here determines check-list order in the UI. */
const ALL_FIELDS: string[] = [
  "nr", "inventarnummer", "sachgesamtheit", "typ", "bezeichnung", "modell", "hersteller",
  "seriennummer", "ain_artikelnr", "firmware",
  "standort_name", "standort_floor_id", "standort_area_id",
  "integration", "netzwerk", "stromversorgung",
  "ip_adresse", "mac_adresse",
  "anschaffungsdatum", "garantie_bis",
  "ha_device_id", "ha_entity_id",
  "funktion", "anmerkungen",
  // v3.0.0: Uebergabe-Doku
  "ohne_ha", "ohne_ha_hinweis", "external_url",
  // v3.1.0 (Roadmap Nr. 19)
  "schalter_gebrueckt", "schalter_gebrueckt_hinweis",
  // v3.2.0 (Roadmap Nr. 26)
  "fest_verbaut",
];

// v3.1.0 (Roadmap Nr. 16): "standort" = Etage > Standort > Name, flache Liste.
type SortKey = "nr" | "standort" | "inventarnummer";  // v3.2.0: Inventarnummer
const SORT_STORAGE_KEY = "gv_export_sort_v1";
const IMAGES_STORAGE_KEY = "gv_export_images_v1";
const IMAGE_KINDS = ["einbauort", "fotos"] as const;

const STORAGE_KEY = "gv_export_fields_v1";
// Die aktive Vorlage muss genauso ueberdauern wie die Feldauswahl. Sonst steht
// sie beim naechsten Oeffnen wieder auf "keine", waehrend die Haken noch da
// sind -- und der PDF-Export baut wieder Detailseiten (Testrunde 05.09.2026).
const PRESET_STORAGE_KEY = "gv_export_preset_v1";

type Format = "pdf" | "xlsx";

interface Props {
  onClose: () => void;
}

/**
 * v2.5.0: modal that shows presets + per-field checkboxes and triggers
 * the actual export with the chosen subset. Persists the last selection
 * in localStorage so opening the modal again shows what you used last.
 */
export function ExportPicker({ onClose }: Props) {
  const [presets, setPresets] = useState<Record<string, string[]>>({});
  const [selected, setSelected] = useState<Set<string>>(() => {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      return raw ? new Set(JSON.parse(raw)) : new Set(ALL_FIELDS);
    } catch {
      return new Set(ALL_FIELDS);
    }
  });

  const [activePreset, setActivePreset] = useState<string | null>(() => {
    try {
      return localStorage.getItem(PRESET_STORAGE_KEY) || null;
    } catch {
      return null;
    }
  });

  useEffect(() => {
    try {
      if (activePreset) localStorage.setItem(PRESET_STORAGE_KEY, activePreset);
      else localStorage.removeItem(PRESET_STORAGE_KEY);
    } catch {}
  }, [activePreset]);

  const [sort, setSort] = useState<SortKey>(() => {
    try {
      const v = localStorage.getItem(SORT_STORAGE_KEY);
      return v === "standort" || v === "inventarnummer" ? v : "nr";
    } catch {
      return "nr";
    }
  });
  useEffect(() => {
    try {
      localStorage.setItem(SORT_STORAGE_KEY, sort);
    } catch {}
  }, [sort]);

  // v3.1.0 (GitHub #26): Bildanhang im PDF
  const [imageKinds, setImageKinds] = useState<Set<string>>(() => {
    try {
      const raw = localStorage.getItem(IMAGES_STORAGE_KEY);
      return new Set(raw ? (JSON.parse(raw) as string[]) : []);
    } catch {
      return new Set();
    }
  });
  const toggleImageKind = (k: string) => {
    const next = new Set(imageKinds);
    if (next.has(k)) next.delete(k);
    else next.add(k);
    setImageKinds(next);
    try {
      localStorage.setItem(IMAGES_STORAGE_KEY, JSON.stringify([...next]));
    } catch {}
  };
  const isSecure = typeof window !== "undefined" ? window.isSecureContext : true;
  const [busy, setBusy] = useState(false);
  const [blocked, setBlocked] = useState(false);

  useEffect(() => {
    apiGet<{ presets: Record<string, string[]> }>("/export/presets")
      .then((r) => setPresets(r?.presets || {}))
      .catch(() => {});
  }, []);

  // v3.1.0 (Roadmap Nr. 5): der Server ist fuehrend, localStorage nur noch
  // Rueckfall. Vorher fiel die eigene Auswahl auf einem anderen Geraet oder
  // nach dem Loeschen der Browserdaten auf Standard zurueck.
  const [serverLoaded, setServerLoaded] = useState(false);
  useEffect(() => {
    apiGet<{ fields: string[] | null; preset: string | null }>("/settings/export_fields")
      .then((r) => {
        if (r?.fields && r.fields.length > 0) {
          setSelected(new Set(r.fields.filter((f) => ALL_FIELDS.includes(f))));
          setActivePreset(r.preset || null);
        }
      })
      .finally(() => setServerLoaded(true));
  }, []);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify([...selected]));
    } catch {}
    // Erst nach dem Laden schreiben, sonst ueberschreibt der lokale Stand
    // beim Oeffnen die Auswahl auf dem Server.
    if (!serverLoaded) return;
    const timer = window.setTimeout(() => {
      apiPost("/settings/export_fields", { fields: [...selected], preset: activePreset });
    }, 400);
    return () => window.clearTimeout(timer);
  }, [selected, activePreset, serverLoaded]);

  const toggle = (f: string) => {
    const next = new Set(selected);
    if (next.has(f)) next.delete(f);
    else next.add(f);
    setSelected(next);
    // Von Hand geaendert: es ist nicht mehr die Vorlage.
    setActivePreset(null);
  };

  // v3.2.0: die aktive Vorlage hervorheben. Sie war gespeichert, aber im
  // Dialog nicht zu erkennen.
  const presetClass = (name: string) =>
    `px-3 py-1.5 rounded-lg text-xs border ${
      activePreset === name
        ? "bg-[#1F4E79] border-[#1F4E79] text-white"
        : "border-gray-200 dark:border-gray-600 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-800"
    }`;

  const applyPreset = (name: "all" | string) => {
    if (name === "all") setSelected(new Set(ALL_FIELDS));
    else if (presets[name]) setSelected(new Set(presets[name]));
    setActivePreset(name);
  };

  const download = async (format: Format) => {
    if (selected.size === 0 || busy) return;
    const fields = [...selected].join(",");
    let url = `${getApiBase()}/export/${format}?fields=${encodeURIComponent(fields)}&sort=${sort}`;
    // Die Rueckbau-Liste geht an einen Handwerker und soll auf ein paar
    // Blatt passen. Detailseiten je Geraet blaehen sie auf 60+ Seiten auf.
    if (format === "pdf" && activePreset === "rueckbau") url += "&details=false";
    if (format === "pdf" && imageKinds.size > 0) url += `&images=${[...imageKinds].join(",")}`;

    setBusy(true);
    setBlocked(false);
    try {
      const ok = await downloadFile(url, `Device_Inventory.${format}`);
      setBlocked(!ok);
    } finally {
      setBusy(false);
    }
  };

  const presetNames = useMemo(() => Object.keys(presets), [presets]);

  return (
    <div
      class="fixed inset-0 z-40 bg-black/50 flex items-center justify-center p-2"
      onClick={onClose}
    >
      <div
        class="bg-white dark:bg-gray-900 rounded-xl max-w-lg w-full max-h-[90vh] flex flex-col"
        onClick={(e) => e.stopPropagation()}
      >
        <div class="p-4 border-b border-gray-200 dark:border-gray-700 flex items-center justify-between">
          <h2 class="text-lg font-semibold text-gray-900 dark:text-gray-100">
            {t("exportPicker.title")}
          </h2>
          <button
            onClick={onClose}
            class="w-8 h-8 rounded-full hover:bg-gray-100 dark:hover:bg-gray-800 flex items-center justify-center text-gray-500"
          >
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
        <div class="p-4 overflow-y-auto flex-1 space-y-3">
          <div>
            <h3 class="text-xs font-medium text-gray-500 dark:text-gray-400 mb-2">
              {t("exportPicker.presets")}
            </h3>
            <div class="flex gap-2 flex-wrap">
              <button
                onClick={() => applyPreset("all")}
                aria-pressed={activePreset === "all"}
                class={presetClass("all")}
              >
                {t("exportPicker.preset.all")}
              </button>
              {presetNames.map((name) => (
                <button
                  key={name}
                  onClick={() => applyPreset(name)}
                  aria-pressed={activePreset === name}
                  class={presetClass(name)}
                >
                  {t(`exportPicker.preset.${name}`) || name}
                </button>
              ))}
            </div>
          </div>
          <div>
            <h3 class="text-xs font-medium text-gray-500 dark:text-gray-400 mb-2">
              {t("exportPicker.sort")}
            </h3>
            <select
              value={sort}
              onChange={(e) => setSort((e.target as HTMLSelectElement).value as SortKey)}
              class="w-full px-3 py-2 rounded-lg text-sm border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300"
            >
              <option value="nr">{t("exportPicker.sort.nr")}</option>
              <option value="standort">{t("exportPicker.sort.standort")}</option>
              <option value="inventarnummer">{t("exportPicker.sort.inventarnummer")}</option>
            </select>
          </div>
          <div>
            <h3 class="text-xs font-medium text-gray-500 dark:text-gray-400 mb-2">
              {t("exportPicker.images")}
            </h3>
            <div class="flex flex-col gap-1">
              {IMAGE_KINDS.map((k) => (
                <label key={k} class="flex items-center gap-2 text-sm cursor-pointer">
                  <input type="checkbox" checked={imageKinds.has(k)} onChange={() => toggleImageKind(k)} />
                  <span class="text-gray-700 dark:text-gray-300">{t(`exportPicker.images.${k}`)}</span>
                </label>
              ))}
            </div>
            <p class="text-[11px] text-gray-400 dark:text-gray-500 mt-1">{t("exportPicker.imagesHint")}</p>
          </div>
          <div>
            <h3 class="text-xs font-medium text-gray-500 dark:text-gray-400 mb-2">
              {t("exportPicker.fields", { count: selected.size, total: ALL_FIELDS.length })}
            </h3>
            <div class="grid grid-cols-2 gap-y-1 gap-x-3">
              {ALL_FIELDS.map((f) => (
                <label key={f} class="flex items-center gap-2 text-sm cursor-pointer">
                  <input
                    type="checkbox"
                    checked={selected.has(f)}
                    onChange={() => toggle(f)}
                  />
                  <span class="text-gray-700 dark:text-gray-300">
                    {t(`exportPicker.field.${f}`) || f}
                  </span>
                </label>
              ))}
            </div>
          </div>
        </div>
        <div class="p-4 border-t border-gray-200 dark:border-gray-700 flex items-center gap-2">
          <button
            onClick={onClose}
            class="px-4 py-2 rounded-xl border border-gray-200 dark:border-gray-600 text-sm font-medium text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-800"
          >
            {t("common.cancel")}
          </button>
          <div class="flex-1" />
          <button
            onClick={() => download("xlsx")}
            disabled={selected.size === 0 || busy}
            class="px-4 py-2 rounded-xl bg-[#4CAF50] text-white text-sm font-medium hover:bg-[#43A047] disabled:opacity-40"
          >
            {t("exportPicker.downloadXlsx")}
          </button>
          <button
            onClick={() => download("pdf")}
            disabled={selected.size === 0 || busy}
            class="px-4 py-2 rounded-xl bg-[#e74c3c] text-white text-sm font-medium hover:bg-[#c0392b] disabled:opacity-40"
          >
            {t("exportPicker.downloadPdf")}
          </button>
        </div>
        {/* Testrunde 05.09.2026, zweiter Anlauf: Chrome blockiert Downloads
            aus einer http-Seite unabhaengig davon, wie die Datei erzeugt wird
            -- auch ueber fetch + Blob. Nachgemessen: die Datei landet als
            "Nicht bestaetigt ....crdownload". Dagegen hilft nur HTTPS, also
            nichts, was das Add-on regeln koennte. Der Hinweis bleibt. */}
        {(!isSecure || blocked) && (
          <p class="px-4 pb-3 text-[11px] text-amber-600 dark:text-amber-400">
            {t("exportPicker.insecureHint")}
          </p>
        )}
      </div>
    </div>
  );
}
