import { useState, useEffect, useMemo } from "preact/hooks";
import { getApiBase } from "../utils/navigate";
import { t } from "../i18n";

export interface ImportCandidate {
  ha_device_id: string;
  bezeichnung: string;
  typ: string;
  hersteller: string | null;
  modell: string | null;
  standort_name: string | null;
  integration: string | null;
}

interface PreviewData {
  candidates: ImportCandidate[];
  skipped_duplicates: number;
  skipped_excluded: number;
  total_ha_devices: number;
}

export interface ImportSelection {
  selected_ids: string[];
  offered_ids: string[];
  decline_unselected: boolean;
}

interface Props {
  onClose: () => void;
  /** Startet den eigentlichen Import mit der Auswahl. */
  onConfirm: (sel: ImportSelection) => void;
}

/**
 * v3.2.0 (Roadmap Nr. 32, GitHub #28): Vorschau vor dem HA-Import.
 *
 * Zeigt nur die Geraete, die der Import neu anlegen wuerde (nach Raum
 * gruppiert, vom Server sortiert). Alles ist vorausgewaehlt. Nicht
 * angehakte Geraete werden auf Wunsch ausgeschlossen und tauchen beim
 * naechsten Import nicht wieder auf. Vorhandene Geraete gleicht der Import
 * in jedem Fall ab (Seriennummer, MAC, Zuordnung) -- deshalb bleibt der
 * Knopf auch ohne Auswahl aktiv.
 */
export function ImportPreview({ onClose, onConfirm }: Props) {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState<PreviewData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [checked, setChecked] = useState<Set<string>>(new Set());
  const [decline, setDecline] = useState(true);
  const [filter, setFilter] = useState("");

  useEffect(() => {
    (async () => {
      try {
        // Grosse Anlagen brauchen fuer die Registry-Abfrage eine Weile.
        const res = await fetch(`${getApiBase()}/ha/import-preview`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: "{}",
          signal: AbortSignal.timeout(300000),
        });
        if (res.status === 409) {
          setError(t("importPreview.running"));
        } else if (!res.ok) {
          setError(t("importPreview.failed"));
        } else {
          const body: PreviewData = await res.json();
          setData(body);
          setChecked(new Set(body.candidates.map((c) => c.ha_device_id)));
        }
      } catch {
        setError(t("importPreview.failed"));
      }
      setLoading(false);
    })();
  }, []);

  const filtered = useMemo(() => {
    if (!data) return [];
    const q = filter.trim().toLowerCase();
    if (!q) return data.candidates;
    return data.candidates.filter((c) =>
      [c.bezeichnung, c.typ, c.hersteller, c.modell, c.standort_name, c.integration]
        .filter(Boolean)
        .some((v) => (v as string).toLowerCase().includes(q)),
    );
  }, [data, filter]);

  // Nach Raum gruppieren; die Reihenfolge kommt sortiert vom Server.
  const groups = useMemo(() => {
    const out: { room: string; items: ImportCandidate[] }[] = [];
    for (const c of filtered) {
      const room = c.standort_name || t("importPreview.noRoom");
      const last = out[out.length - 1];
      if (last && last.room === room) last.items.push(c);
      else out.push({ room, items: [c] });
    }
    return out;
  }, [filtered]);

  const toggle = (id: string) => {
    const next = new Set(checked);
    if (next.has(id)) next.delete(id);
    else next.add(id);
    setChecked(next);
  };

  const allFilteredChecked = filtered.length > 0 && filtered.every((c) => checked.has(c.ha_device_id));
  const toggleAllFiltered = () => {
    const next = new Set(checked);
    if (allFilteredChecked) filtered.forEach((c) => next.delete(c.ha_device_id));
    else filtered.forEach((c) => next.add(c.ha_device_id));
    setChecked(next);
  };

  const candidates = data?.candidates || [];
  const unchecked = candidates.length - checked.size;

  const confirm = () => {
    if (!data) return;
    onConfirm({
      selected_ids: candidates.filter((c) => checked.has(c.ha_device_id)).map((c) => c.ha_device_id),
      offered_ids: candidates.map((c) => c.ha_device_id),
      decline_unselected: decline && unchecked > 0,
    });
  };

  return (
    <div class="fixed inset-0 z-40 bg-black/50 flex items-center justify-center p-2" onClick={onClose}>
      <div
        class="bg-white dark:bg-gray-900 rounded-xl max-w-3xl w-full max-h-[90vh] flex flex-col"
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-label={t("importPreview.title")}
      >
        <div class="p-4 border-b border-gray-200 dark:border-gray-700 flex items-center justify-between gap-3">
          <div class="flex-1 min-w-0">
            <h2 class="text-lg font-semibold text-gray-900 dark:text-gray-100">{t("importPreview.title")}</h2>
            <p class="text-xs text-gray-500 dark:text-gray-400 mt-0.5">{t("importPreview.subtitle")}</p>
          </div>
          <button
            onClick={onClose}
            class="w-8 h-8 rounded-full hover:bg-gray-100 dark:hover:bg-gray-800 flex items-center justify-center text-gray-500"
            aria-label={t("common.close")}
          >
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <div class="p-4 overflow-y-auto flex-1">
          {loading && <p class="text-sm text-gray-500 text-center py-8">{t("importPreview.loading")}</p>}
          {error && <p class="text-sm text-red-500 text-center py-8">{error}</p>}
          {data && (
            <p class="text-xs text-gray-500 dark:text-gray-400 mb-3">
              {t("importPreview.summary", {
                candidates: candidates.length,
                selected: checked.size,
                existing: data.skipped_duplicates,
                excluded: data.skipped_excluded,
              })}
            </p>
          )}
          {data && candidates.length === 0 && (
            <p class="text-sm text-gray-600 dark:text-gray-300 text-center py-6">{t("importPreview.none")}</p>
          )}
          {data && candidates.length > 0 && (
            <div>
              <div class="flex items-center gap-2 mb-3">
                <input
                  type="text"
                  value={filter}
                  onInput={(e) => setFilter((e.target as HTMLInputElement).value)}
                  placeholder={t("importPreview.filterPlaceholder")}
                  class="flex-1 px-3 py-1.5 rounded-lg text-sm bg-gray-50 dark:bg-gray-700 border border-gray-200 dark:border-gray-600 text-gray-800 dark:text-gray-200 placeholder:text-gray-400 dark:placeholder:text-gray-400"
                />
                <button onClick={toggleAllFiltered} class="text-xs text-gray-600 dark:text-gray-400 hover:underline">
                  {allFilteredChecked ? t("bulk.deselectAll") : t("bulk.selectAll")}
                </button>
              </div>
              {groups.map((g) => (
                <div key={g.room} class="mb-3">
                  <h3 class="text-xs font-semibold uppercase tracking-wide text-gray-500 dark:text-gray-400 mb-1">
                    {g.room} <span class="font-normal normal-case">({g.items.length})</span>
                  </h3>
                  <div class="space-y-1">
                    {g.items.map((c) => {
                      const isChecked = checked.has(c.ha_device_id);
                      return (
                        <label
                          key={c.ha_device_id}
                          class={`flex items-start gap-3 p-2 rounded-lg border cursor-pointer ${
                            isChecked
                              ? "bg-blue-50 dark:bg-blue-900/20 border-blue-200 dark:border-blue-800"
                              : "bg-gray-50 dark:bg-gray-800 border-gray-200 dark:border-gray-700 opacity-60"
                          }`}
                        >
                          <input type="checkbox" checked={isChecked} onChange={() => toggle(c.ha_device_id)} class="mt-1" />
                          <div class="flex-1 min-w-0 text-sm">
                            <div class="font-medium text-gray-800 dark:text-gray-200 truncate">{c.bezeichnung}</div>
                            <div class="text-xs text-gray-500 dark:text-gray-400 truncate">
                              {[c.typ, [c.hersteller, c.modell].filter(Boolean).join(" "), c.integration]
                                .filter(Boolean)
                                .join(" · ")}
                            </div>
                          </div>
                        </label>
                      );
                    })}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div class="p-4 border-t border-gray-200 dark:border-gray-700 space-y-3">
          {data && candidates.length > 0 && (
            <label class="flex items-start gap-2 text-sm text-gray-700 dark:text-gray-300 cursor-pointer">
              <input
                type="checkbox"
                checked={decline}
                onChange={(e) => setDecline((e.target as HTMLInputElement).checked)}
                class="mt-0.5"
              />
              <span>
                {t("importPreview.declineOption", { count: unchecked })}
                <span class="block text-xs text-gray-500 dark:text-gray-400">{t("importPreview.declineHint")}</span>
              </span>
            </label>
          )}
          <div class="flex items-center gap-2">
            <button
              onClick={onClose}
              class="px-4 py-2 rounded-xl border border-gray-200 dark:border-gray-600 text-sm font-medium text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-800"
            >
              {t("common.cancel")}
            </button>
            <div class="flex-1" />
            <button
              onClick={confirm}
              disabled={!data}
              class="px-4 py-2 rounded-xl bg-[#4CAF50] text-white text-sm font-medium hover:bg-[#43A047] disabled:opacity-40"
            >
              {checked.size > 0
                ? t("importPreview.applyButton", { count: checked.size })
                : t("importPreview.applyNoneButton")}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
