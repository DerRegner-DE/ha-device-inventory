import { Fragment } from "preact";
import { useState, useCallback, useEffect, useRef, useMemo } from "preact/hooks";
import { liveQuery } from "dexie";
import { useDevices, type WarrantyStatus, type SortKey, type CareFilter, type FestFilter } from "../hooks/useDevices";
import { missingLabelKey, setCareFlagBulk, type MissingKey } from "../utils/care";
import { DeviceCard } from "./DeviceCard";
import { EmptyStart } from "./EmptyStart";
import { FilterBar } from "./FilterBar";
import { DonutFilters, type DonutFilterKey } from "./DonutFilters";
import { t } from "../i18n";
import { useLanguage } from "../i18n";
import { getDeviceLimit, hasFeature } from "../license";
import { useLicense } from "../license/useLicense";
import { apiPost, apiPut } from "../api/client";
import { showUndoToast } from "./UndoToast";
import { db, type Device } from "../db/schema";
import { DEVICE_TYPES, INTEGRATIONS } from "../utils/constants";
import { useCategories, sortedCategoryOptions } from "./CategoryManager";

const WARRANTY_LABEL_KEY: Record<string, string> = {
  ok: "dashboard.warrantyOk",
  warning: "dashboard.warrantyWarning",
  expired: "dashboard.warrantyExpired",
  none: "dashboard.warrantyNone",
};

// v2.5.3: Bug 4 — sort Bulk-Edit dropdowns alphabetically by label.
const OTHER_BULK_IDS = new Set(["Sonstiges", "Nicht angebunden"]);

export function DeviceList() {
  useLanguage();
  const license = useLicense();

  // v3.1.0 (Roadmap Nr. 6): Sammelbearbeitung bietet die Kategorien aus der
  // Verwaltung an (inkl. eigener), nicht nur die festen DEVICE_TYPES.
  const categories = useCategories();
  const sortedTypes = useMemo(
    () => categories.length > 0
      ? sortedCategoryOptions(categories)
      : [...DEVICE_TYPES].sort((a, b) => {
          const ao = OTHER_BULK_IDS.has(a.id);
          const bo = OTHER_BULK_IDS.has(b.id);
          if (ao && !bo) return 1;
          if (!ao && bo) return -1;
          return t(a.labelKey).localeCompare(t(b.labelKey), undefined, { sensitivity: "base" });
        }).map((dt) => ({ value: dt.id, label: t(dt.labelKey), isCustom: false })),
    [categories],
  );
  const [search, _setSearch] = useState(() => sessionStorage.getItem("gv_filter_search") || "");
  const [activeType, _setActiveType] = useState(() => sessionStorage.getItem("gv_filter_type") || "");
  const [sortKey, _setSortKey] = useState<SortKey>(() =>
    (sessionStorage.getItem("gv_sort") as SortKey) || "updated_desc"
  );
  const setSortKey = useCallback((v: SortKey) => {
    sessionStorage.setItem("gv_sort", v);
    _setSortKey(v);
  }, []);
  const [activeNetwork, _setActiveNetwork] = useState(() => sessionStorage.getItem("gv_filter_netzwerk") || "");
  const [activePower, _setActivePower] = useState(() => sessionStorage.getItem("gv_filter_power") || "");
  const [activeWarranty, _setActiveWarranty] = useState(() => sessionStorage.getItem("gv_filter_warranty") || "");
  // v2.5.3: Bug 5 — integration/manufacturer/area filters land from the
  // clickable bar charts on the Dashboard.
  const [activeIntegration, _setActiveIntegration] = useState(() => sessionStorage.getItem("gv_filter_integration") || "");
  const [activeManufacturer, _setActiveManufacturer] = useState(() => sessionStorage.getItem("gv_filter_manufacturer") || "");
  const [activeArea, _setActiveArea] = useState(() => sessionStorage.getItem("gv_filter_area") || "");
  // v2.6.0 (Forum): collapse multi-channel groups by default? Persisted in
  // sessionStorage so it survives accidental tab navigation but resets on
  // a fresh session.
  const [parentsOnly, _setParentsOnly] = useState(
    () => sessionStorage.getItem("gv_filter_parents_only") === "1",
  );
  const setParentsOnly = useCallback((on: boolean) => {
    if (on) sessionStorage.setItem("gv_filter_parents_only", "1");
    else sessionStorage.removeItem("gv_filter_parents_only");
    _setParentsOnly(on);
  }, []);
  const setSearch = useCallback((v: string) => { sessionStorage.setItem("gv_filter_search", v); _setSearch(v); }, []);
  const setActiveType = useCallback((v: string) => { sessionStorage.setItem("gv_filter_type", v); _setActiveType(v); }, []);
  const clearNetwork = useCallback(() => { sessionStorage.removeItem("gv_filter_netzwerk"); _setActiveNetwork(""); }, []);
  const clearPower = useCallback(() => { sessionStorage.removeItem("gv_filter_power"); _setActivePower(""); }, []);
  const clearWarranty = useCallback(() => { sessionStorage.removeItem("gv_filter_warranty"); _setActiveWarranty(""); }, []);
  const clearIntegration = useCallback(() => { sessionStorage.removeItem("gv_filter_integration"); _setActiveIntegration(""); }, []);
  const clearManufacturer = useCallback(() => { sessionStorage.removeItem("gv_filter_manufacturer"); _setActiveManufacturer(""); }, []);
  const clearArea = useCallback(() => { sessionStorage.removeItem("gv_filter_area"); _setActiveArea(""); }, []);
  // v3.2.0 (Roadmap Nr. 9 / Nr. 26): Pflegestand, "fest verbaut" und "Angabe
  // fehlt" als Filter. Sie wirken zusaetzlich zu den Filtern aus den Grafiken.
  const [activeCare, _setActiveCare] = useState(() => sessionStorage.getItem("gv_filter_care") || "");
  const [activeFest, _setActiveFest] = useState(() => sessionStorage.getItem("gv_filter_fest") || "");
  const [activeMissing, _setActiveMissing] = useState(() => sessionStorage.getItem("gv_filter_missing") || "");
  const setSessionFilter = (key: string, setter: (v: string) => void) => (v: string) => {
    if (v) sessionStorage.setItem(key, v);
    else sessionStorage.removeItem(key);
    setter(v);
  };
  const setActiveCare = useCallback(setSessionFilter("gv_filter_care", _setActiveCare), []);
  const setActiveFest = useCallback(setSessionFilter("gv_filter_fest", _setActiveFest), []);
  const setActiveMissing = useCallback(setSessionFilter("gv_filter_missing", _setActiveMissing), []);
  const isPro = hasFeature("ha_sync");
  const deviceLimit = getDeviceLimit();
  const [selectMode, setSelectMode] = useState(false);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [bulkAction, setBulkAction] = useState<string | null>(null);
  const [bulkValue, setBulkValue] = useState("");
  const [bulkBusy, setBulkBusy] = useState(false);
  const [bulkError, setBulkError] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const confirmTimer = useRef<number | null>(null);

  // Unfiltered device list — drives the donut aggregations so the overview
  // stays stable regardless of the current filter selection.
  const [allDevices, setAllDevices] = useState<Device[]>([]);
  useEffect(() => {
    const sub = liveQuery(() => db.devices.toArray()).subscribe({
      next: setAllDevices,
      error: () => {},
    });
    return () => sub.unsubscribe();
  }, []);

  const { devices, loading } = useDevices({
    typ: activeType || undefined,
    netzwerk: activeNetwork || undefined,
    stromversorgung: activePower || undefined,
    warranty: (activeWarranty || undefined) as WarrantyStatus | undefined,
    integration: activeIntegration || undefined,
    hersteller: activeManufacturer || undefined,
    standort_area_id: activeArea || undefined,
    search: search || undefined,
    // v3.2.0: Sortierung nach Inventarnummer ist Pro; ohne Lizenz zurueck
    // auf die Standard-Reihenfolge.
    sort: sortKey === "inventarnummer_asc" && !hasFeature("ha_sync") ? "updated_desc" : sortKey,
    parentsOnly: parentsOnly || undefined,
    care: (activeCare || undefined) as CareFilter | undefined,
    // "fest verbaut" ist ein Pro-Uebergabe-Feld; ohne Lizenz greift der
    // (evtl. noch gespeicherte) Filter nicht.
    festVerbaut: isPro ? ((activeFest || undefined) as FestFilter | undefined) : undefined,
    missing: (activeMissing || undefined) as MissingKey | "any" | undefined,
    pro: isPro,
  });

  // v3.2.0 (Roadmap Nr. 26): Sortierung "Raum" zeigt Raum-Ueberschriften.
  const groupByRoom = sortKey === "standort_asc";
  const roomCounts = useMemo(() => {
    const m = new Map<string, number>();
    if (groupByRoom) for (const d of devices) {
      const room = d.standort_name || "";
      m.set(room, (m.get(room) ?? 0) + 1);
    }
    return m;
  }, [devices, groupByRoom]);
  const anyFilter = !!(search || activeType || activeNetwork || activePower || activeWarranty ||
    activeIntegration || activeManufacturer || activeArea || parentsOnly ||
    activeCare || (isPro && activeFest) || activeMissing);

  // Count children we're hiding so the toggle UI can show how many are
  // collapsed (e.g. "Nur Hauptgeräte (24 Kinder ausgeblendet)").
  const hiddenChildrenCount = parentsOnly
    ? allDevices.filter((d) => !!d.parent_uuid).length
    : 0;

  // v2.6.0: pass the set of populated device types to FilterBar so it can
  // suppress empty chips. Built from the unfiltered list so the chip count
  // stays stable as the user filters around.
  const usedTypeSet = useMemo(() => {
    const s = new Set<string>();
    for (const d of allDevices) {
      if (d.typ) s.add(d.typ);
    }
    return s;
  }, [allDevices]);

  // v3.1.0 (Roadmap Nr. 14): feste Liste plus alle Integrationen im Bestand.
  const sortedIntegrations = useMemo(() => {
    const ids = new Set(INTEGRATIONS.map((i) => i.id));
    for (const d of allDevices) if (d.integration) ids.add(d.integration);
    return [...ids].sort((a, b) => {
      const ao = OTHER_BULK_IDS.has(a);
      const bo = OTHER_BULK_IDS.has(b);
      if (ao && !bo) return 1;
      if (!ao && bo) return -1;
      return a.localeCompare(b, undefined, { sensitivity: "base" });
    });
  }, [allDevices]);

  // Donut segment click: replaces whatever was active, stays on the list view.
  const applyDonutFilter = useCallback((key: DonutFilterKey, value: string) => {
    sessionStorage.removeItem("gv_filter_type");
    sessionStorage.removeItem("gv_filter_netzwerk");
    sessionStorage.removeItem("gv_filter_power");
    sessionStorage.removeItem("gv_filter_warranty");
    sessionStorage.removeItem("gv_filter_integration");
    sessionStorage.removeItem("gv_filter_manufacturer");
    sessionStorage.removeItem("gv_filter_area");
    _setActiveType("");
    _setActiveNetwork("");
    _setActivePower("");
    _setActiveWarranty("");
    _setActiveIntegration("");
    _setActiveManufacturer("");
    _setActiveArea("");
    if (!value) return;
    sessionStorage.setItem(key, value);
    if (key === "gv_filter_type") _setActiveType(value);
    else if (key === "gv_filter_netzwerk") _setActiveNetwork(value);
    else if (key === "gv_filter_power") _setActivePower(value);
    else if (key === "gv_filter_warranty") _setActiveWarranty(value);
    else if (key === "gv_filter_integration") _setActiveIntegration(value);
    else if (key === "gv_filter_manufacturer") _setActiveManufacturer(value);
    else if (key === "gv_filter_area") _setActiveArea(value);
  }, []);

  const extraChips: { label: string; onClear: () => void }[] = [];
  if (activeNetwork) extraChips.push({ label: `${t("dashboard.byNetwork")}: ${activeNetwork}`, onClear: clearNetwork });
  if (activePower) extraChips.push({ label: `${t("dashboard.byPower")}: ${activePower}`, onClear: clearPower });
  if (activeWarranty) extraChips.push({
    label: `${t("dashboard.warrantyStatus")}: ${t(WARRANTY_LABEL_KEY[activeWarranty] ?? activeWarranty)}`,
    onClear: clearWarranty,
  });
  if (activeIntegration) extraChips.push({ label: `${t("dashboard.byIntegration")}: ${activeIntegration}`, onClear: clearIntegration });
  if (activeManufacturer) extraChips.push({ label: `${t("dashboard.byManufacturer")}: ${activeManufacturer}`, onClear: clearManufacturer });
  if (activeArea) {
    // v3.1.1: Raumname statt HA-Kennung, Ueberschrift ohne "(Top 10)".
    const areaName = allDevices.find((d) => d.standort_area_id === activeArea && d.standort_name)?.standort_name;
    extraChips.push({ label: `${t("detail.location")}: ${areaName || activeArea}`, onClear: clearArea });
  }
  if (activeMissing) {
    extraChips.push({
      label: activeMissing === "any"
        ? t("care.filterMissingAny")
        : t("care.filterMissing", { field: t(missingLabelKey(activeMissing as MissingKey)) }),
      onClear: () => setActiveMissing(""),
    });
  }

  const toggleSelect = (uuid: string) => {
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(uuid)) next.delete(uuid);
      else next.add(uuid);
      return next;
    });
  };

  const selectAll = () => {
    if (selected.size === devices.length) {
      setSelected(new Set());
    } else {
      setSelected(new Set(devices.map((d) => d.uuid)));
    }
  };

  const exitSelectMode = () => {
    setSelectMode(false);
    setSelected(new Set());
    setBulkAction(null);
    setBulkValue("");
    setBulkError(false);
    setConfirmDelete(false);
    if (confirmTimer.current) { clearTimeout(confirmTimer.current); confirmTimer.current = null; }
  };

  // v3.2.0: Der Weg ist ein PUT. Bis 3.1.1 ging hier ein POST hinaus, der
  // Server antwortete 405, und die Aenderung stand trotzdem in der lokalen
  // Liste -- sie kam nie am Server (Export, andere Browser, HA) an. Jetzt
  // wird lokal nur geaendert, was der Server angenommen hat.
  const handleBulkUpdate = async (field: string, value: string | null) => {
    if (selected.size === 0) return;
    setBulkBusy(true);
    setBulkError(false);
    const uuids = [...selected];
    const res = await apiPut<{ updated: number }>("/devices/bulk/update", {
      uuids,
      updates: { [field]: value },
    });
    if (res) {
      await db.devices.where("uuid").anyOf(uuids).modify((d: any) => { d[field] = value; });
      exitSelectMode();
    } else {
      setBulkError(true);
    }
    setBulkBusy(false);
  };

  // v3.2.0 (Roadmap Nr. 9 / Nr. 26): Pflegestand und "fest verbaut" fuer die
  // Auswahl setzen. Wert = "<feld>:<wert>".
  const handleBulkMark = async (choice: string) => {
    if (!choice || selected.size === 0) return;
    const [field, value] = choice.split(":");
    if (field === "fest_verbaut") {
      await handleBulkUpdate("fest_verbaut", value || null);
      return;
    }
    setBulkBusy(true);
    setBulkError(false);
    const ok = await setCareFlagBulk([...selected], field as "reviewed" | "focus", value === "1");
    if (ok) exitSelectMode();
    else setBulkError(true);
    setBulkBusy(false);
  };

  // Inline two-tap delete confirmation — works inside HA Ingress, where
  // window.confirm() is blocked by the iframe sandbox.
  const handleBulkDeleteClick = async () => {
    if (selected.size === 0) return;
    if (!confirmDelete) {
      setConfirmDelete(true);
      confirmTimer.current = window.setTimeout(() => {
        setConfirmDelete(false);
        confirmTimer.current = null;
      }, 4000);
      return;
    }
    if (confirmTimer.current) { clearTimeout(confirmTimer.current); confirmTimer.current = null; }
    setBulkBusy(true);
    const uuids = [...selected];
    // Cache the full rows before we delete from IndexedDB so we can
    // re-insert them if the user clicks Undo on the toast.
    const cachedRows = await db.devices.where("uuid").anyOf(uuids).toArray();
    try {
      await apiPost("/devices/bulk/delete", { uuids });
      await db.devices.where("uuid").anyOf(uuids).delete();
      exitSelectMode();
      showUndoToast(
        t("undo.bulkDeleted", { count: uuids.length }),
        async () => {
          await apiPost("/devices/bulk/restore", { uuids });
          if (cachedRows.length) await db.devices.bulkPut(cachedRows);
        },
      );
    } catch {
      // silent
    }
    setBulkBusy(false);
  };

  return (
    <div>
      <FilterBar
        search={search}
        onSearchChange={setSearch}
        activeType={activeType}
        onTypeChange={setActiveType}
        usedTypes={usedTypeSet}
      />

      {allDevices.length > 0 && (
        <div class="px-4 -mt-2 mb-3">
          <DonutFilters devices={allDevices} onSelect={applyDonutFilter} compact />
        </div>
      )}

      {extraChips.length > 0 && (
        <div class="px-4 mb-2 flex flex-wrap gap-2">
          {extraChips.map((chip) => (
            <button
              key={chip.label}
              onClick={chip.onClear}
              class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#1F4E79] text-white text-xs font-medium hover:bg-[#1a4268]"
            >
              <span>{chip.label}</span>
              <svg class="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          ))}
        </div>
      )}

      {/* v3.2.0 (Roadmap Nr. 9 / Nr. 26): Pflegestand und "fest verbaut".
          Bleibt auch bei leerem Ergebnis stehen, damit sich der Filter
          wieder aendern laesst. */}
      {allDevices.length > 0 && !selectMode && (
        <div class="px-4 mb-2 flex flex-wrap gap-2">
          <select
            value={activeCare}
            onChange={(e) => setActiveCare((e.target as HTMLSelectElement).value)}
            class={`text-xs rounded-lg border px-2 py-1 ${
              activeCare
                ? "bg-[#1F4E79] text-white border-[#1F4E79]"
                : "border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300"
            }`}
            title={t("care.title")}
            aria-label={t("care.title")}
          >
            <option value="">{t("care.filterAll")}</option>
            <option value="unreviewed">{t("care.filterUnreviewed")}</option>
            <option value="reviewed">{t("care.filterReviewed")}</option>
            <option value="focus">{t("care.filterFocus")}</option>
          </select>
          {isPro && (
            <select
              value={activeFest}
              onChange={(e) => setActiveFest((e.target as HTMLSelectElement).value)}
              class={`text-xs rounded-lg border px-2 py-1 ${
                activeFest
                  ? "bg-[#1F4E79] text-white border-[#1F4E79]"
                  : "border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300"
              }`}
              title={t("detail.hardwired")}
              aria-label={t("detail.hardwired")}
            >
              <option value="">{t("care.festAll")}</option>
              <option value="yes">{t("care.festYes")}</option>
              <option value="no">{t("care.festNo")}</option>
              <option value="unknown">{t("care.festUnknown")}</option>
            </select>
          )}
        </div>
      )}

      {devices.length > 0 && (
        <div class="px-4 flex items-center justify-between mb-2 gap-2">
          <p class="text-xs text-gray-400 px-1 flex-1 min-w-0 truncate">
            {selectMode
              ? t("bulk.selected", { count: selected.size, total: devices.length })
              : deviceLimit < Infinity
              ? t("license.deviceLimit", { count: devices.length, limit: deviceLimit })
              : devices.length !== 1
              ? t("devices.countPlural", { count: devices.length })
              : t("devices.countSingular", { count: devices.length })}
          </p>
          {!selectMode && (
            <>
              {/* v2.6.0 (Forum): only render the parents-only toggle if at
                  least one parent-child relation exists in the dataset —
                  otherwise it's just clutter. */}
              {allDevices.some((d) => d.parent_uuid) && (
                <button
                  type="button"
                  onClick={() => setParentsOnly(!parentsOnly)}
                  class={`text-xs px-2 py-1 rounded-lg border ${
                    parentsOnly
                      ? "bg-[#1F4E79] text-white border-[#1F4E79]"
                      : "border-gray-200 dark:border-gray-600 text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-800"
                  }`}
                  title={
                    parentsOnly
                      ? t("devices.parentsOnlyOff")
                      : t("devices.parentsOnlyOn")
                  }
                >
                  {parentsOnly
                    ? t("devices.parentsOnlyActive", { count: hiddenChildrenCount })
                    : t("devices.parentsOnlyToggle")}
                </button>
              )}
              <select
                value={sortKey === "inventarnummer_asc" && !hasFeature("ha_sync") ? "updated_desc" : sortKey}
                onChange={(e) => setSortKey((e.target as HTMLSelectElement).value as SortKey)}
                class="text-xs rounded-lg border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 px-2 py-1"
                title={t("devices.sortBy")}
              >
                <option value="updated_desc">{t("devices.sort.updated_desc")}</option>
                <option value="bezeichnung_asc">{t("devices.sort.bezeichnung_asc")}</option>
                <option value="bezeichnung_desc">{t("devices.sort.bezeichnung_desc")}</option>
                <option value="typ_asc">{t("devices.sort.typ_asc")}</option>
                <option value="hersteller_asc">{t("devices.sort.hersteller_asc")}</option>
                <option value="standort_asc">{t("devices.sort.standort_asc")}</option>
                {hasFeature("ha_sync") && (
                  <option value="inventarnummer_asc">{t("devices.sort.inventarnummer_asc")}</option>
                )}
                <option value="warranty_soonest">{t("devices.sort.warranty_soonest")}</option>
              </select>
            </>
          )}
          {/* v2.6.0 (Forum): "Auswählen"-Button präsenter — als Ghost-Button
              mit Border, sodass User ihn beim ersten Hingucken finden. */}
          {/* v3.1.0: Sammelbearbeitung ist Pro (README/Lizenzseite). */}
          <button
            type="button"
            onClick={() => (selectMode ? exitSelectMode() : setSelectMode(true))}
            disabled={!selectMode && !hasFeature("ha_sync")}
            class={`text-xs px-3 py-1 rounded-lg font-medium border transition-colors disabled:opacity-50 disabled:pointer-events-none ${
              selectMode
                ? "bg-gray-100 dark:bg-gray-700 border-gray-300 dark:border-gray-500 text-gray-700 dark:text-gray-200"
                : "border-[#1F4E79] text-[#1F4E79] dark:border-blue-400 dark:text-blue-300 hover:bg-[#1F4E79] hover:text-white dark:hover:text-white"
            }`}
          >
            {selectMode ? t("bulk.cancel") : t("bulk.select")}
            {!selectMode && !hasFeature("ha_sync") && " (Pro)"}
          </button>
        </div>
      )}

      {selectMode && devices.length > 0 && (
        <div class="px-5 mb-2">
          <button onClick={selectAll} class="text-xs text-[#1F4E79] dark:text-blue-300 font-medium">
            {selected.size === devices.length ? t("bulk.deselectAll") : t("bulk.selectAll")}
          </button>
        </div>
      )}

      <div class="px-4 space-y-3">
        {loading ? (
          <div class="text-center py-12 text-gray-400">
            <div class="animate-spin w-8 h-8 border-2 border-[#1F4E79] border-t-transparent rounded-full mx-auto mb-3" />
            {t("devices.loading")}
          </div>
        ) : devices.length === 0 && !anyFilter ? (
          <EmptyStart />
        ) : devices.length === 0 ? (
          <div class="text-center py-12 text-gray-400">
            <svg
              class="w-16 h-16 mx-auto mb-3 text-gray-200"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="1"
                d="M9 12h6m-3-3v6m-7 4h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
              />
            </svg>
            <p class="text-sm">{t("devices.noDevicesFound")}</p>
            {anyFilter && (
              <button
                onClick={() => {
                  setSearch("");
                  setActiveType("");
                  clearNetwork();
                  clearPower();
                  clearWarranty();
                  clearIntegration();
                  clearManufacturer();
                  clearArea();
                  setParentsOnly(false);
                  setActiveCare("");
                  setActiveFest("");
                  setActiveMissing("");
                }}
                class="mt-2 text-[#1F4E79] dark:text-blue-300 text-sm font-medium"
              >
                {t("devices.resetFilter")}
              </button>
            )}
          </div>
        ) : (
          <>
            {devices.map((device, idx) => {
              const room = device.standort_name || "";
              const showRoom = groupByRoom
                && (idx === 0 || (devices[idx - 1].standort_name || "") !== room);
              return (
              <Fragment key={device.uuid}>
              {showRoom && (
                <h3
                  class="pt-2 px-1 text-xs font-semibold uppercase tracking-wide text-gray-500 dark:text-gray-400"
                  data-testid="room-heading"
                >
                  {room || t("devices.noRoom")}{" "}
                  <span class="font-normal normal-case">({roomCounts.get(room) ?? 0})</span>
                </h3>
              )}
              <div class="flex items-center gap-2">
                {selectMode && (
                  <button
                    onClick={() => toggleSelect(device.uuid)}
                    class={`w-6 h-6 rounded-md border-2 flex items-center justify-center shrink-0 transition-colors ${
                      selected.has(device.uuid)
                        ? "bg-[#1F4E79] border-[#1F4E79]"
                        : "border-gray-300 dark:border-gray-500"
                    }`}
                  >
                    {selected.has(device.uuid) && (
                      <svg class="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M5 13l4 4L19 7" />
                      </svg>
                    )}
                  </button>
                )}
                <div class="flex-1 min-w-0">
                  {/* Im Auswahlmodus waehlt ein Klick auf die Zeile aus, statt das
                      Geraet zu oeffnen -- sonst war die Auswahl beim Zurueckkommen weg
                      (Box-Test 14.12.2026). */}
                  <DeviceCard
                    device={device}
                    onSelect={selectMode ? () => toggleSelect(device.uuid) : undefined}
                  />
                </div>
              </div>
              </Fragment>
              );
            })}
            {/* Platz fuer die Sammelleiste, damit sie die letzten Karten
                nicht verdeckt (auf dem Handy ist sie zweizeilig). */}
            {selectMode && <div class="h-24 sm:h-12" aria-hidden="true" />}
          </>
        )}
      </div>

      {/* Bulk action bar — v2.6.0 (Forum): now mirrors the DeviceDetail
          bottom action row (same fixed-bar style + flex-1 button slots),
          and is always visible while in select mode so the user can see
          the available actions even before picking devices. Action buttons
          stay disabled until at least one device is checked. */}
      {selectMode && (
        <div
          class="fixed left-0 right-0 bg-white dark:bg-gray-800 border-t border-gray-200 dark:border-gray-700 px-4 py-3 z-40"
          style="bottom: calc(4rem + max(env(safe-area-inset-bottom, 0px), 12px));"
        >
          {bulkError && (
            <p class="text-xs text-red-600 dark:text-red-400 mb-2" role="alert">{t("bulk.failed")}</p>
          )}
          {!bulkAction ? (
            // v3.2.0: Mit "Markieren" sind es fuenf Knoepfe. Auf dem Handy
            // stehen die drei Aktionen oben, Abbrechen und Loeschen darunter;
            // ab Tablet-Breite alles in einer Zeile wie bisher.
            <div class="grid grid-cols-3 sm:flex gap-2 sm:gap-3">
              <button
                type="button"
                onClick={exitSelectMode}
                class="order-4 sm:order-none flex-1 py-2.5 rounded-xl border border-gray-200 dark:border-gray-600 text-sm font-medium text-gray-600 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer"
              >
                {t("bulk.cancel")}
              </button>
              <button
                type="button"
                onClick={() => setBulkAction("typ")}
                disabled={selected.size === 0}
                class="flex-1 py-2.5 rounded-xl bg-[#1F4E79] text-white text-sm font-medium hover:bg-[#1a4268] cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
              >
                {t("bulk.changeType")}
              </button>
              <button
                type="button"
                onClick={() => setBulkAction("integration")}
                disabled={selected.size === 0}
                class="flex-1 py-2.5 rounded-xl bg-[#2d6da3] text-white text-sm font-medium hover:bg-[#245d8e] cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
              >
                {t("bulk.changeIntegration")}
              </button>
              {/* v3.2.0 (Roadmap Nr. 9 / Nr. 26) */}
              <button
                type="button"
                onClick={() => setBulkAction("mark")}
                disabled={selected.size === 0}
                class="flex-1 py-2.5 rounded-xl bg-[#3d7a5f] text-white text-sm font-medium hover:bg-[#336650] cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
              >
                {t("bulk.mark")}
              </button>
              <button
                type="button"
                onClick={handleBulkDeleteClick}
                disabled={bulkBusy || selected.size === 0}
                class={`order-5 sm:order-none col-span-2 sm:col-span-1 py-2.5 px-4 rounded-xl text-white text-sm font-medium cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed transition-colors ${
                  confirmDelete
                    ? "bg-red-700 hover:bg-red-800 ring-2 ring-red-300"
                    : "bg-red-500 hover:bg-red-600"
                }`}
              >
                {confirmDelete ? t("bulk.deleteConfirmInline") : t("bulk.delete")}
              </button>
            </div>
          ) : (
            <div class="flex gap-2 items-center">
              <select
                value={bulkValue}
                onChange={(e) => setBulkValue((e.target as HTMLSelectElement).value)}
                class="flex-1 px-3 py-2 bg-white dark:bg-gray-700 border border-gray-200 dark:border-gray-600 rounded-lg text-sm text-gray-800 dark:text-gray-200"
              >
                <option value="">{t("bulk.selectValue")}</option>
                {bulkAction === "typ" &&
                  sortedTypes.map((c) => (
                    <option key={c.value} value={c.value}>
                      {c.label}
                    </option>
                  ))}
                {bulkAction === "integration" &&
                  sortedIntegrations.map((id) => (
                    <option key={id} value={id}>{id}</option>
                  ))}
                {bulkAction === "mark" && [
                  <option key="r1" value="reviewed:1">{t("care.markReviewed")}</option>,
                  <option key="r0" value="reviewed:0">{t("care.markUnreviewed")}</option>,
                  <option key="f1" value="focus:1">{t("care.setFocus")}</option>,
                  <option key="f0" value="focus:0">{t("care.unsetFocus")}</option>,
                  <option key="v1" value="fest_verbaut:yes">{t("care.festYes")}</option>,
                  <option key="v0" value="fest_verbaut:no">{t("care.festNo")}</option>,
                  <option key="vu" value="fest_verbaut:">{t("care.festUnknown")}</option>,
                ]}
              </select>
              <button
                type="button"
                onClick={() => (bulkAction === "mark" ? handleBulkMark(bulkValue) : handleBulkUpdate(bulkAction, bulkValue))}
                disabled={!bulkValue || bulkBusy}
                class="px-4 py-2 rounded-lg bg-[#1F4E79] text-white text-xs font-medium disabled:opacity-50"
              >
                {t("bulk.apply")}
              </button>
              <button
                type="button"
                onClick={() => { setBulkAction(null); setBulkValue(""); setBulkError(false); }}
                class="px-3 py-2 text-gray-500 dark:text-gray-300 text-xs"
              >
                {t("bulk.cancel")}
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
