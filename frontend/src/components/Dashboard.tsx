import { useState, useEffect } from "preact/hooks";
import { navigate } from "../utils/navigate";
import { liveQuery } from "dexie";
import { db, type Device } from "../db/schema";
import { getAreaName, getDeviceTypeLabel } from "../utils/constants";
import { t } from "../i18n";
import { useLanguage } from "../i18n";
import { getDeviceLimit, hasFeature } from "../license";
import { careStats, missingLabelKey } from "../utils/care";
import { useLicense } from "../license/useLicense";
import { DonutFilters, type DonutFilterKey } from "./DonutFilters";
import { EmptyStart } from "./EmptyStart";

interface CountItem {
  label: string;
  count: number;
  filterKey: string;
  filterValue: string;
}

export function Dashboard() {
  useLanguage();
  const license = useLicense();
  const [devices, setDevices] = useState<Device[]>([]);
  const [loading, setLoading] = useState(true);
  const deviceLimit = getDeviceLimit();

  useEffect(() => {
    const sub = liveQuery(() => db.devices.toArray()).subscribe({
      next: (result) => {
        setDevices(result);
        setLoading(false);
      },
      error: () => setLoading(false),
    });
    return () => sub.unsubscribe();
  }, []);

  if (loading) {
    return (
      <div class="flex items-center justify-center py-20">
        <div class="animate-spin w-8 h-8 border-2 border-[#1F4E79] border-t-transparent rounded-full" />
      </div>
    );
  }

  const total = devices.length;

  const byType = new Map<string, number>();
  const byArea = new Map<string, number>();
  const byIntegration = new Map<string, number>();
  const byManufacturer = new Map<string, number>();
  // v3.1.1: Raumnamen aus den Geraeten (HA-Import), nicht aus der festen
  // Beispielliste FLOORS -- die kennt nur Demo-Raeume, echte Anlagen sahen
  // hier die HA-Kennung (z. B. "buro" statt "Buero").
  const areaNames = new Map<string, string>();

  for (const d of devices) {
    byType.set(d.typ, (byType.get(d.typ) ?? 0) + 1);
    if (d.standort_area_id) {
      byArea.set(d.standort_area_id, (byArea.get(d.standort_area_id) ?? 0) + 1);
      if (d.standort_name && !areaNames.has(d.standort_area_id)) areaNames.set(d.standort_area_id, d.standort_name);
    }
    if (d.integration) byIntegration.set(d.integration, (byIntegration.get(d.integration) ?? 0) + 1);
    if (d.hersteller) byManufacturer.set(d.hersteller, (byManufacturer.get(d.hersteller) ?? 0) + 1);
  }

  const areaCounts: CountItem[] = [...byArea.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 10)
    .map(([id, count]) => ({
      label: areaNames.get(id) ?? getAreaName(id),
      count,
      filterKey: "area",
      filterValue: id,
    }));

  const integrationCounts: CountItem[] = [...byIntegration.entries()]
    .sort((a, b) => b[1] - a[1])
    .map(([label, count]) => ({
      label,
      count,
      filterKey: "integration",
      filterValue: label,
    }));

  const manufacturerCounts: CountItem[] = [...byManufacturer.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 10)
    .map(([label, count]) => ({
      label,
      count,
      filterKey: "manufacturer",
      filterValue: label,
    }));

  const recentDevices = [...devices]
    .sort((a, b) => new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime())
    .slice(0, 5);

  // v3.2.0 (Roadmap Nr. 9): Pflegestand
  const care = careStats(devices, hasFeature("ha_sync"));
  const applyCareAndGo = (key: "gv_filter_care" | "gv_filter_missing", value: string) => {
    for (const k of [
      "gv_filter_type", "gv_filter_netzwerk", "gv_filter_power", "gv_filter_warranty",
      "gv_filter_integration", "gv_filter_manufacturer", "gv_filter_area", "gv_filter_search",
      "gv_filter_care", "gv_filter_fest", "gv_filter_missing",
    ]) sessionStorage.removeItem(k);
    sessionStorage.setItem(key, value);
    // "Angabe fehlt" zaehlt nur ungepruefte Geraete -- die Liste zeigt dieselben.
    if (key === "gv_filter_missing") sessionStorage.setItem("gv_filter_care", "unreviewed");
    navigate("/devices");
  };

  // Clear all chart-driven filters and navigate to /devices with one filter set.
  const applyFilterAndGo = (key: DonutFilterKey, value: string) => {
    sessionStorage.removeItem("gv_filter_type");
    sessionStorage.removeItem("gv_filter_netzwerk");
    sessionStorage.removeItem("gv_filter_power");
    sessionStorage.removeItem("gv_filter_warranty");
    sessionStorage.removeItem("gv_filter_integration");
    sessionStorage.removeItem("gv_filter_manufacturer");
    sessionStorage.removeItem("gv_filter_area");
    sessionStorage.removeItem("gv_filter_search");
    sessionStorage.removeItem("gv_filter_care");
    sessionStorage.removeItem("gv_filter_fest");
    sessionStorage.removeItem("gv_filter_missing");
    if (value) sessionStorage.setItem(key, value);
    navigate("/devices");
  };

  // v2.5.3: Bug 5 — bar-chart rows (Nach Hersteller / Nach Integration /
  // Nach Standort) are clickable now, matching the donuts. Maps the row's
  // ``filterKey`` + ``filterValue`` to the appropriate sessionStorage
  // filter and jumps to the device list.
  const applyCountFilter = (filterKey: string, filterValue: string) => {
    const key =
      filterKey === "integration"
        ? "gv_filter_integration"
        : filterKey === "manufacturer"
          ? "gv_filter_manufacturer"
          : filterKey === "area"
            ? "gv_filter_area"
            : null;
    if (!key) return;
    applyFilterAndGo(key as DonutFilterKey, filterValue);
  };

  return (
    <div class="p-4 space-y-6">
      {/* Total count header */}
      <div class="bg-gradient-to-br from-[#1F4E79] to-[#2d6da3] rounded-2xl p-5 text-white">
        <p class="text-white/70 text-xs font-medium uppercase tracking-wider">{t("dashboard.total")}</p>
        <p class="text-4xl font-bold mt-1">{total}</p>
        <p class="text-white/70 text-sm mt-1">
          {deviceLimit < Infinity
            ? t("license.deviceLimit", { count: total, limit: deviceLimit })
            : total !== 1
            ? t("dashboard.devicesCountPlural", { count: total })
            : t("dashboard.devicesCount", { count: total })}
        </p>
        <div class="flex gap-4 mt-4">
          <div>
            <p class="text-2xl font-semibold">{byType.size}</p>
            <p class="text-white/60 text-xs">{t("dashboard.types")}</p>
          </div>
          <div>
            <p class="text-2xl font-semibold">{byArea.size}</p>
            <p class="text-white/60 text-xs">{t("dashboard.locations")}</p>
          </div>
          <div>
            <p class="text-2xl font-semibold">{byIntegration.size}</p>
            <p class="text-white/60 text-xs">{t("dashboard.integrations")}</p>
          </div>
        </div>
      </div>

      {total === 0 && <EmptyStart />}

      {total > 0 && (
        <DonutFilters devices={devices} onSelect={applyFilterAndGo} />
      )}

      {/* v3.2.0 (Roadmap Nr. 9): Pflegestand -- wie weit ist der Bestand
          durchgesehen, und welche Angaben fehlen noch? */}
      {total > 0 && (
        <div data-testid="care-overview">
          <h3 class="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3">{t("care.title")}</h3>
          <div class="bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700 divide-y divide-gray-50 dark:divide-gray-700">
            <div class="px-4 py-3">
              <div class="flex justify-between text-xs text-gray-600 dark:text-gray-400 mb-1.5">
                <span>{t("care.progress", { reviewed: care.reviewed, total: care.total })}</span>
                <span class="font-semibold text-gray-700 dark:text-gray-300">
                  {Math.round((care.reviewed / care.total) * 100)}%
                </span>
              </div>
              <div class="h-2 bg-gray-100 dark:bg-gray-700 rounded-full overflow-hidden">
                <div class="h-full bg-green-500 rounded-full transition-all" style={{ width: `${(care.reviewed / care.total) * 100}%` }} />
              </div>
              <div class="flex flex-wrap gap-2 mt-3">
                <button
                  type="button"
                  onClick={() => applyCareAndGo("gv_filter_care", "unreviewed")}
                  disabled={care.total === care.reviewed}
                  class="text-xs px-2.5 py-1 rounded-full bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600 disabled:opacity-50 disabled:pointer-events-none"
                >
                  {t("care.openCount", { count: care.total - care.reviewed })}
                </button>
                <button
                  type="button"
                  onClick={() => applyCareAndGo("gv_filter_care", "focus")}
                  disabled={care.focus === 0}
                  class="text-xs px-2.5 py-1 rounded-full bg-amber-100 dark:bg-amber-900/30 text-amber-800 dark:text-amber-300 hover:bg-amber-200 dark:hover:bg-amber-900/50 disabled:opacity-50 disabled:pointer-events-none"
                >
                  {t("care.focusCount", { count: care.focus })}
                </button>
              </div>
            </div>
            {care.missing.length > 0 && (
              <div class="px-4 pt-2.5 pb-1 text-[11px] text-gray-400 dark:text-gray-500">{t("care.missingIntro")}</div>
            )}
            {care.missing.map((m) => (
              <div
                key={m.key}
                role="button"
                tabIndex={0}
                onClick={() => applyCareAndGo("gv_filter_missing", m.key)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") { e.preventDefault(); applyCareAndGo("gv_filter_missing", m.key); }
                }}
                class="flex items-center gap-3 px-4 py-2.5 cursor-pointer hover:bg-gray-50 dark:hover:bg-gray-700/60 focus:bg-gray-50 dark:focus:bg-gray-700/60 focus:outline-none"
              >
                <span class="text-xs text-gray-600 dark:text-gray-400 w-40 truncate shrink-0">{t(missingLabelKey(m.key))}</span>
                <div class="flex-1 h-2 bg-gray-100 dark:bg-gray-700 rounded-full overflow-hidden">
                  <div class="h-full bg-amber-400 rounded-full transition-all" style={{ width: `${(m.count / care.total) * 100}%` }} />
                </div>
                <span class="text-xs font-semibold text-gray-700 dark:text-gray-300 w-8 text-right">{m.count}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {areaCounts.length > 0 && (
        <CountSection title={t("dashboard.byLocation")} items={areaCounts} onItemClick={applyCountFilter} />
      )}

      {manufacturerCounts.length > 0 && (
        <CountSection title={t("dashboard.byManufacturer")} items={manufacturerCounts} onItemClick={applyCountFilter} />
      )}

      {integrationCounts.length > 0 && (
        <CountSection title={t("dashboard.byIntegration")} items={integrationCounts} onItemClick={applyCountFilter} />
      )}

      {recentDevices.length > 0 && (
        <div>
          <h3 class="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3">{t("dashboard.recentlyEdited")}</h3>
          <div class="space-y-2">
            {recentDevices.map((d) => (
              <div
                key={d.uuid}
                onClick={() => navigate(`/devices/${d.uuid}`)}
                class="flex items-center justify-between bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700 px-4 py-3 cursor-pointer hover:bg-gray-50 dark:hover:bg-gray-700"
              >
                <div class="min-w-0">
                  <p class="text-sm font-medium text-gray-800 dark:text-gray-200 truncate">{d.bezeichnung}</p>
                  <p class="text-[10px] text-gray-400">
                    {new Date(d.updated_at).toLocaleString("de-DE")}
                  </p>
                </div>
                <span class="text-[10px] px-2 py-0.5 rounded-full bg-gray-100 dark:bg-gray-700 text-gray-500 dark:text-gray-400 shrink-0 ml-2">
                  {t(getDeviceTypeLabel(d.typ))}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function CountSection({
  title,
  items,
  onItemClick,
}: {
  title: string;
  items: CountItem[];
  onItemClick?: (filterKey: string, filterValue: string) => void;
}) {
  const maxCount = Math.max(...items.map((i) => i.count));

  return (
    <div>
      <h3 class="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3">{title}</h3>
      <div class="bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700 divide-y divide-gray-50 dark:divide-gray-700">
        {items.map((item) => {
          const clickable = onItemClick && item.filterKey && item.filterValue;
          return (
            <div
              key={item.label}
              role={clickable ? "button" : undefined}
              tabIndex={clickable ? 0 : undefined}
              onClick={clickable ? () => onItemClick!(item.filterKey!, item.filterValue!) : undefined}
              onKeyDown={
                clickable
                  ? (e) => {
                      if (e.key === "Enter" || e.key === " ") {
                        e.preventDefault();
                        onItemClick!(item.filterKey!, item.filterValue!);
                      }
                    }
                  : undefined
              }
              class={`flex items-center gap-3 px-4 py-2.5 ${
                clickable
                  ? "cursor-pointer hover:bg-gray-50 dark:hover:bg-gray-700/60 focus:bg-gray-50 dark:focus:bg-gray-700/60 focus:outline-none"
                  : ""
              }`}
            >
              <span class="text-xs text-gray-600 dark:text-gray-400 w-28 truncate shrink-0">{item.label}</span>
              <div class="flex-1 h-2 bg-gray-100 dark:bg-gray-700 rounded-full overflow-hidden">
                <div
                  class="h-full bg-[#1F4E79] dark:bg-[#4a90c4] rounded-full transition-all"
                  style={{ width: `${(item.count / maxCount) * 100}%` }}
                />
              </div>
              <span class="text-xs font-semibold text-gray-700 dark:text-gray-300 w-8 text-right">{item.count}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
