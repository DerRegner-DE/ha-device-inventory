import { useState, useEffect, useRef } from "preact/hooks";
import { navigate } from "../utils/navigate";
import { useDevice } from "../hooks/useDevices";
import { db, type Photo } from "../db/schema";
import { getAreaName, getFloorForArea, getDeviceTypeLabel } from "../utils/constants";
import { t } from "../i18n";
import { useLanguage } from "../i18n";
import { apiDelete, apiGet, apiPost, getPhotoUrl, getDocuments, getDocumentUrl, deleteDocument, uploadDocument, addDocumentLink, type DocumentItem } from "../api/client";
import { showUndoToast } from "./UndoToast";
import { AttachmentsSection } from "./AttachmentsSection";
import { HistorySection } from "./HistorySection";
import { MergeDialog } from "./MergeDialog";
import { hasFeature } from "../license";
import { localConflicts, type InventoryConflict } from "../utils/inventory";
import { missingFields, missingLabelKey, setCareFlag } from "../utils/care";

/** Map device integration/type to HA setup URL */
function getHaSetupUrl(device: { ha_device_id?: string; integration?: string; typ?: string; hersteller?: string }): string | null {
  // If we have a HA device ID, link directly to the device page
  if (device.ha_device_id) {
    return `/config/devices/device/${device.ha_device_id}`;
  }

  return null;
}

interface DeviceDetailProps {
  uuid?: string;
}

/**
 * v2.5.0: Shows parent-of and children-of relationships for grouped
 * sub-devices (typically Shelly 2PM → 2 channels, Tuya hubs, etc. where HA's
 * `via_device_id` points at a logical parent). Renders nothing if there's
 * no parent and no children — the common case.
 */
function RelatedDevicesSection({ uuid, parentUuid }: { uuid: string; parentUuid?: string | null }) {
  const [children, setChildren] = useState<Array<{
    uuid: string;
    bezeichnung: string | null;
    typ: string | null;
  }>>([]);
  const [parent, setParent] = useState<{ uuid: string; bezeichnung: string } | null>(null);

  useEffect(() => {
    apiGet<{ children: typeof children }>(`/devices/${uuid}/children`)
      .then((data) => setChildren(data?.children || []))
      .catch(() => {});
    if (parentUuid) {
      apiGet<{ uuid: string; bezeichnung: string }>(`/devices/${parentUuid}`)
        .then((p) => p && setParent({ uuid: p.uuid, bezeichnung: p.bezeichnung }))
        .catch(() => {});
    } else {
      setParent(null);
    }
  }, [uuid, parentUuid]);

  if (!parent && children.length === 0) return null;

  return (
    <div class="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 p-4 space-y-3">
      {parent && (
        <div>
          <h3 class="text-xs font-medium text-gray-400 dark:text-gray-500 mb-1">
            {t("detail.partOf")}
          </h3>
          <button
            onClick={() => navigate(`/devices/${parent.uuid}`)}
            class="text-sm text-[#1F4E79] dark:text-[#7ab5d6] hover:underline"
          >
            {parent.bezeichnung}
          </button>
        </div>
      )}
      {children.length > 0 && (
        <div>
          <h3 class="text-xs font-medium text-gray-400 dark:text-gray-500 mb-2">
            {t("detail.children", { count: children.length })}
          </h3>
          <div class="space-y-1">
            {children.map((c) => (
              <button
                key={c.uuid}
                onClick={() => navigate(`/devices/${c.uuid}`)}
                class="block w-full text-left px-3 py-2 rounded-lg bg-gray-50 dark:bg-gray-700 hover:bg-gray-100 dark:hover:bg-gray-600 text-sm"
              >
                <span class="text-gray-800 dark:text-gray-200">{c.bezeichnung || "(unnamed)"}</span>
                {c.typ && (
                  <span class="ml-2 text-xs text-gray-500 dark:text-gray-400">{c.typ}</span>
                )}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}


function InfoRow({ label, value }: { label: string; value?: string }) {
  if (!value) return null;
  return (
    <div class="flex justify-between items-start py-2.5 border-b border-gray-50 dark:border-gray-700 last:border-b-0">
      <span class="text-xs text-gray-400 dark:text-gray-500 shrink-0 w-28">{label}</span>
      <span class="text-sm text-gray-800 dark:text-gray-200 text-right break-all">{value}</span>
    </div>
  );
}

export function DeviceDetail({ uuid }: DeviceDetailProps) {
  useLanguage();
  const { device, loading } = useDevice(uuid);
  const [reviewedLocal, setReviewedLocal] = useState<number | null>(null);
  const [focusLocal, setFocusLocal] = useState<number | null>(null);
  // Nach dem Speichern gilt wieder der Datensatz (auch bei Aenderung von
  // einem anderen Browser aus).
  useEffect(() => { setReviewedLocal(null); }, [device?.reviewed]);
  useEffect(() => { setFocusLocal(null); }, [device?.focus]);
  const [photo, setPhoto] = useState<Photo | null>(null);
  const [photoUrl, setPhotoUrl] = useState<string | null>(null);
  const blobUrlRef = useRef<string | null>(null);
  const [showMerge, setShowMerge] = useState(false);
  // v3.2.0 (Forum #93): doppelt vergebene Inventarnummer anzeigen. Kann trotz
  // Pruefung im Formular entstehen (Excel-Import, Wiederherstellen aus dem
  // Papierkorb, Bearbeitung offline auf zwei Geraeten).
  const [invConflicts, setInvConflicts] = useState<InventoryConflict[]>([]);
  useEffect(() => {
    // Ohne Pro kein Hinweis -- beheben koennte man ihn dann ohnehin nicht.
    if (!device?.inventarnummer || !hasFeature("ha_sync")) { setInvConflicts([]); return; }
    let cancelled = false;
    db.devices.toArray().then((all) => {
      if (!cancelled) setInvConflicts(localConflicts(all, device.inventarnummer || "", device.sachgesamtheit === "yes", device.uuid));
    });
    return () => { cancelled = true; };
  }, [device?.uuid, device?.inventarnummer, device?.sachgesamtheit]);

  useEffect(() => {
    if (!uuid) return;

    // Try local IndexedDB first (has blob for same-device access)
    db.photos
      .where("device_uuid")
      .equals(uuid)
      .and((p) => p.is_primary)
      .first()
      .then((p) => {
        if (p) {
          setPhoto(p);
          if (p.blob) {
            const url = URL.createObjectURL(p.blob);
            blobUrlRef.current = url;
            setPhotoUrl(url);
          } else if (p.url) {
            setPhotoUrl(p.url);
          }
        } else if (device?.photos && device.photos.length > 0) {
          // No local photo - use server photo URL
          const primary = device.photos.find((ph: any) => ph.is_primary) || device.photos[0];
          setPhotoUrl(getPhotoUrl(primary.uuid));
        }
      });

    return () => {
      if (blobUrlRef.current) {
        URL.revokeObjectURL(blobUrlRef.current);
        blobUrlRef.current = null;
      }
    };
  }, [uuid, device]);

  if (loading) {
    return (
      <div class="flex items-center justify-center py-20">
        <div class="animate-spin w-8 h-8 border-2 border-[#1F4E79] border-t-transparent rounded-full" />
      </div>
    );
  }

  if (!device) {
    return (
      <div class="text-center py-20 px-4">
        <p class="text-gray-400 mb-4">{t("detail.notFound")}</p>
        <button
          onClick={() => navigate("/devices")}
          class="text-[#1F4E79] text-sm font-medium"
        >
          {t("detail.backToList")}
        </button>
      </div>
    );
  }

  // v3.2.0 (Roadmap Nr. 9): Pflegestand dieses Geraets
  const isReviewed = reviewedLocal !== null ? reviewedLocal === 1 : device.reviewed === 1;
  const isFocus = focusLocal !== null ? focusLocal === 1 : device.focus === 1;
  const missing = missingFields(device, hasFeature("ha_sync"));
  const floor = device.standort_area_id
    ? getFloorForArea(device.standort_area_id)
    : undefined;

  const handleDelete = async () => {
    const mqttEnabled = localStorage.getItem("gv_mqtt_enabled") === "true";
    const msg = mqttEnabled
      ? t("detail.confirmDeleteMqtt")
      : t("detail.confirmDelete");
    if (!confirm(msg)) return;
    // Cache before deletion so the undo callback can re-insert locally.
    const cachedDevice = { ...device };
    const cachedPhotos = await db.photos.where("device_uuid").equals(device.uuid).toArray();
    await db.devices.delete(device.uuid);
    await db.photos.where("device_uuid").equals(device.uuid).delete();
    await apiDelete(`/devices/${device.uuid}`, "device", device.uuid);
    navigate("/devices");
    showUndoToast(
      t("undo.deviceDeleted", { name: cachedDevice.bezeichnung || "—" }),
      async () => {
        await apiPost(`/devices/${cachedDevice.uuid}/restore`, {});
        await db.devices.put(cachedDevice);
        if (cachedPhotos.length) await db.photos.bulkPut(cachedPhotos);
      },
    );
  };

  // v2.5.3 (Bug 8): open the HA device page in a new tab so desktop users
  // don't lose the Geräteverwaltung view (used to be yanked out via
  // window.top.location.assign).
  //
  // v2.6.0: detect the Companion App via UA and navigate window.top to keep
  // the in-app webview. Tablet field report showed this still escapes to
  // the system browser on Android tablet Companion — likely because writing
  // window.top.location from inside the Ingress iframe is routed by the
  // WebView's link interceptor as an external navigation.
  //
  // v2.6.3: use HA Companion's homeassistant:// deep-link scheme when the UA
  // matches. The OS hands the URL to the Companion, which performs the
  // navigation natively without leaving the app. The Geräteverwaltung
  // iframe stays mounted in the background and the user returns via the
  // back gesture.
  const openInHA = () => {
    const url = getHaSetupUrl(device);
    if (!url) return;
    const isHaCompanion = /Home\s*Assistant/i.test(
      navigator.userAgent || "",
    );
    if (isHaCompanion) {
      // Strip the leading slash so the deep-link path is well-formed:
      //   homeassistant://navigate/config/devices/device/<id>
      const path = url.startsWith("/") ? url.slice(1) : url;
      window.location.href = `homeassistant://navigate/${path}`;
    } else {
      window.open(url, "_blank", "noopener,noreferrer");
    }
  };

  return (
    <div class="p-4 pt-2 space-y-4 pb-24">
      {/* v2.5.3: Bug 7 — the top back-arrow was a duplicate of the bottom
          nav's "Zurück" button and confused users. Removed. */}

      {photoUrl && (
        <img
          src={photoUrl}
          alt={device.bezeichnung}
          class="w-full max-h-64 object-contain rounded-xl bg-gray-100 dark:bg-gray-800"
        />
      )}

      <div class="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 p-4">
        <div class="flex items-start gap-3 mb-4">
          <div class="w-12 h-12 rounded-lg bg-[#1F4E79]/10 dark:bg-[#1F4E79]/20 flex items-center justify-center shrink-0">
            <span class="text-[#1F4E79] dark:text-[#7ab5d6] text-xl font-bold">
              {device.bezeichnung.charAt(0).toUpperCase()}
            </span>
          </div>
          <div>
            <h2 class="text-lg font-semibold text-gray-900 dark:text-gray-100">{device.bezeichnung}</h2>
            <span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-[#1F4E79]/10 dark:bg-[#1F4E79]/20 text-[#1F4E79] dark:text-[#7ab5d6]">
              {t(getDeviceTypeLabel(device.typ))}
            </span>
            {/* v3.2.0 (Roadmap Nr. 9): Pflegestand -- geprueft und "im Fokus
                behalten". Beides seit 3.2.0 am Server gespeichert. */}
            <div class="flex flex-wrap gap-1.5 mt-1.5">
              <button
                type="button"
                onClick={async (e) => {
                  e.stopPropagation();
                  setReviewedLocal(isReviewed ? 0 : 1);
                  await setCareFlag(device.uuid, "reviewed", !isReviewed);
                }}
                class={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium cursor-pointer transition-colors ${
                  isReviewed
                    ? "bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400"
                    : "bg-gray-100 dark:bg-gray-700 text-gray-500 dark:text-gray-400 hover:bg-green-50 dark:hover:bg-green-900/20"
                }`}
                title={isReviewed ? t("care.markUnreviewed") : t("care.markReviewed")}
                aria-pressed={isReviewed}
              >
                {isReviewed ? (
                  <svg class="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" /></svg>
                ) : (
                  <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 20 20" stroke="currentColor"><circle cx="10" cy="10" r="7" stroke-width="1.5" /></svg>
                )}
                {isReviewed ? t("care.reviewed") : t("care.unreviewed")}
              </button>
              <button
                type="button"
                onClick={async (e) => {
                  e.stopPropagation();
                  setFocusLocal(isFocus ? 0 : 1);
                  await setCareFlag(device.uuid, "focus", !isFocus);
                }}
                class={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium cursor-pointer transition-colors ${
                  isFocus
                    ? "bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-400"
                    : "bg-gray-100 dark:bg-gray-700 text-gray-500 dark:text-gray-400 hover:bg-amber-50 dark:hover:bg-amber-900/20"
                }`}
                title={isFocus ? t("care.unsetFocus") : t("care.setFocus")}
                aria-pressed={isFocus}
              >
                <svg class="w-3.5 h-3.5" fill={isFocus ? "currentColor" : "none"} viewBox="0 0 20 20" stroke="currentColor" stroke-width={isFocus ? 0 : 1.5}>
                  <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92z" clip-rule="evenodd" />
                </svg>
                {isFocus ? t("care.focus") : t("care.setFocus")}
              </button>
            </div>
          </div>
        </div>

        <InfoRow
          label={t("detail.inventoryNumber")}
          value={device.inventarnummer
            ? device.inventarnummer + (device.sachgesamtheit === "yes" ? ` (${t("form.assetGroup")})` : "")
            : undefined}
        />
        {invConflicts.length > 0 && (
          <div class="mx-4 my-2 p-2.5 rounded-lg bg-amber-50 dark:bg-amber-900/30 border border-amber-200 dark:border-amber-800 text-xs text-amber-800 dark:text-amber-200" role="status">
            <p class="font-medium">{t("detail.inventoryNumberDuplicate")}</p>
            <ul class="list-disc ml-4 mt-1">
              {invConflicts.map((c) => (
                <li key={c.uuid}>
                  <a class="underline" href="#" onClick={(e) => { e.preventDefault(); navigate(`/devices/${c.uuid}`); }}>{c.bezeichnung}</a>
                </li>
              ))}
            </ul>
          </div>
        )}
        <InfoRow label={t("detail.model")} value={device.modell} />
        <InfoRow label={t("detail.manufacturer")} value={device.hersteller} />
        <InfoRow
          label={t("detail.location")}
          value={
            device.standort_area_id
              ? `${device.standort_name || getAreaName(device.standort_area_id)}${floor ? ` (${floor.name})` : ""}`
              : undefined
          }
        />
        <InfoRow label={t("detail.integration")} value={device.integration} />
        <InfoRow label={t("detail.network")} value={device.netzwerk} />
        <InfoRow label={t("detail.power")} value={device.stromversorgung} />
        <InfoRow label={t("detail.ip")} value={device.ip_adresse} />
        <InfoRow label={t("detail.mac")} value={device.mac_adresse} />
        <InfoRow label={t("detail.firmware")} value={device.firmware} />
        <InfoRow label={t("detail.serial")} value={device.seriennummer} />
        <InfoRow label={t("detail.purchaseDate")} value={device.anschaffungsdatum} />
        <InfoRow label={t("detail.warrantyUntil")} value={device.garantie_bis} />
        <InfoRow label={t("detail.entityId")} value={device.ha_entity_id} />
        <InfoRow label={t("detail.deviceId")} value={device.ha_device_id} />
      </div>

      {/* v2.5.0: parent/children grouping (Shelly-style sub-devices) */}
      {uuid && <RelatedDevicesSection uuid={uuid} parentUuid={(device as any).parent_uuid} />}

      {/* v3.0.0: Uebergabe-Doku — bewusst als eigene Karte ueber den
          Notizen, damit sie beim Durchblaettern nicht untergeht. */}
      {/* v3.2.0 (Roadmap Nr. 9): Was fehlt diesem Geraet noch? Nur solange es
          nicht als geprueft abgehakt ist. */}
      {!isReviewed && missing.length > 0 && (
        <div class="rounded-xl border border-dashed border-gray-300 dark:border-gray-600 px-4 py-3 text-xs text-gray-600 dark:text-gray-300" data-testid="care-missing">
          <span class="font-medium">{t("care.missingTitle")}</span>{" "}
          {missing.map((k) => t(missingLabelKey(k))).join(", ")}
          <span class="block text-[11px] text-gray-400 dark:text-gray-500 mt-1">{t("care.missingHint")}</span>
        </div>
      )}

      {(device.ohne_ha || device.schalter_gebrueckt || device.fest_verbaut || device.external_url) && (
        <div class="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 p-4 space-y-3">
          {/* v3.2.0 (Roadmap Nr. 26): fest verbaut */}
          {device.fest_verbaut && (
            <div>
              <h3 class="text-xs font-medium text-gray-400 dark:text-gray-500 mb-1">{t("detail.hardwired")}</h3>
              <p class="text-sm text-gray-700 dark:text-gray-300">
                {device.fest_verbaut === "yes" ? t("detail.hardwiredYes") : t("detail.hardwiredNo")}
              </p>
            </div>
          )}
          {/* v3.1.0 (Roadmap Nr. 19): ueberbrueckter Wandschalter */}
          {device.schalter_gebrueckt && (
            <div>
              <h3 class="text-xs font-medium text-gray-400 dark:text-gray-500 mb-1">{t("detail.bridgedSwitch")}</h3>
              <p class="text-sm text-gray-700 dark:text-gray-300">
                {device.schalter_gebrueckt === "yes" ? t("detail.bridgedSwitchYes") : t("detail.bridgedSwitchNo")}
              </p>
              {device.schalter_gebrueckt_hinweis && (
                <p class="text-sm text-gray-500 dark:text-gray-400 whitespace-pre-wrap mt-1">
                  {device.schalter_gebrueckt_hinweis}
                </p>
              )}
            </div>
          )}
          {device.ohne_ha && (
            <div>
              <h3 class="text-xs font-medium text-gray-400 dark:text-gray-500 mb-1">{t("detail.withoutHa")}</h3>
              <p class="text-sm text-gray-700 dark:text-gray-300">
                {device.ohne_ha === "yes" ? t("detail.withoutHaYes") : t("detail.withoutHaNo")}
              </p>
              {device.ohne_ha_hinweis && (
                <p class="text-sm text-gray-500 dark:text-gray-400 whitespace-pre-wrap mt-1">
                  {device.ohne_ha_hinweis}
                </p>
              )}
            </div>
          )}
          {device.external_url && (
            <div>
              <h3 class="text-xs font-medium text-gray-400 dark:text-gray-500 mb-1">{t("detail.externalUrl")}</h3>
              {/* Gleiche Absicherung wie bei Dokument-Links: ohne Schema
                  loest der Browser relativ zum Ingress-Pfad auf (401). */}
              <a
                href={absoluteLinkUrl(device.external_url)}
                target="_blank"
                rel="noopener noreferrer"
                class="text-sm text-blue-600 dark:text-blue-400 underline break-all"
              >
                {device.external_url}
              </a>
              <p class="text-[11px] text-gray-400 dark:text-gray-500 mt-1">{t("detail.externalUrlHint")}</p>
            </div>
          )}
        </div>
      )}

      {(device.funktion || device.anmerkungen) && (
        <div class="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 p-4 space-y-3">
          {device.funktion && (
            <div>
              <h3 class="text-xs font-medium text-gray-400 dark:text-gray-500 mb-1">{t("detail.function")}</h3>
              <p class="text-sm text-gray-700 dark:text-gray-300 whitespace-pre-wrap">{device.funktion}</p>
            </div>
          )}
          {device.anmerkungen && (
            <div>
              <h3 class="text-xs font-medium text-gray-400 dark:text-gray-500 mb-1">{t("detail.notes")}</h3>
              <p class="text-sm text-gray-700 dark:text-gray-300 whitespace-pre-wrap">{device.anmerkungen}</p>
            </div>
          )}
        </div>
      )}

      {/* v2.5.3: Bug 6 — show Einbauort-Bilder + Dokumente read-only on
          the detail view. All mutating actions (upload/delete/link) live
          in the edit form so "Bearbeiten" is where users expect to make
          changes. Hidden entirely when empty. */}
      {uuid && <AttachmentsSection deviceUuid={uuid} readOnly />}

      {uuid && <HistorySection deviceUuid={uuid} />}

      {uuid && <DocumentsSection deviceUuid={uuid} readOnly />}

      {/* v3.1.0 (Roadmap Nr. 15): Dubletten zusammenfuehren */}
      <div class="text-center">
        <button
          type="button"
          onClick={() => setShowMerge(true)}
          class="text-xs text-[#1F4E79] dark:text-[#7ab5d6] hover:underline"
        >
          {t("merge.open")}
        </button>
      </div>
      {showMerge && <MergeDialog source={device} onClose={() => setShowMerge(false)} />}

      <div class="text-center text-[10px] text-gray-300 py-2">
        {t("detail.created")}: {new Date(device.created_at).toLocaleString("de-DE")}
        {" | "}
        {t("detail.updated")}: {new Date(device.updated_at).toLocaleString("de-DE")}
      </div>

      {/* v2.5.3: Bug 9 — the "In HA anzeigen" button used to be a separate
          full-width section above the bottom nav. User feedback: the action
          belongs with the other nav actions (back / edit) and works better
          as a middle button between them. */}
      <div class="fixed left-0 right-0 bg-white dark:bg-gray-800 border-t border-gray-200 dark:border-gray-700 px-4 py-3 flex gap-3 z-30" style="bottom: calc(4rem + max(env(safe-area-inset-bottom, 0px), 12px));">
        {/* v2.6.0: when this device is a child of another (parent_uuid set),
            "Zurück" should land on the parent — not jump straight to the
            global list. Forum feedback: drilling Parent → Child → Back used
            to skip the parent and dump the user one level too high. */}
        <button
          onClick={() => navigate(
            device.parent_uuid ? `/devices/${device.parent_uuid}` : "/devices",
          )}
          class="flex-1 py-2.5 rounded-xl border border-gray-200 dark:border-gray-600 text-sm font-medium text-gray-600 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer"
        >
          {t("common.back")}
        </button>
        {device.ha_device_id && getHaSetupUrl(device) && (
          <button
            onClick={openInHA}
            class="flex-1 py-2.5 rounded-xl bg-[#4CAF50] text-white text-sm font-medium hover:bg-[#43A047] cursor-pointer inline-flex items-center justify-center gap-1.5"
            title={t("detail.setupInHADesc")}
          >
            <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
            </svg>
            {t("detail.showInHA")}
          </button>
        )}
        <button
          onClick={() => navigate(`/devices/${device.uuid}/edit`)}
          class="flex-1 py-2.5 rounded-xl bg-[#1F4E79] text-white text-sm font-medium hover:bg-[#1a4268] cursor-pointer"
        >
          {t("common.edit")}
        </button>
        <button
          onClick={handleDelete}
          class="py-2.5 px-4 rounded-xl bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 text-sm font-medium hover:bg-red-100 dark:hover:bg-red-900/50 cursor-pointer"
        >
          {t("common.delete")}
        </button>
      </div>
    </div>
  );
}

// ----- Documents Section -----

// v2.5.3: Bug 10 — thumbnail preview for image documents instead of making
// users download them just to check what they are. The HA Companion App
// on tablets can't open direct-download links and used to show an access
// error; a thumbnail sidesteps that completely.
const IMAGE_RE = /\.(jpe?g|png|gif|webp|bmp)$/i;

// Render-time safety net for links saved before v2.6.6, when a bare host like
// "heise.de" was stored verbatim. Without a scheme the browser treats it as a
// relative URL, which resolves into the HA Ingress path and 401s. New links are
// already normalized server-side; this fixes the historical rows on display.
const SCHEME_RE = /^[a-z][a-z0-9+.-]*:\/\//i;
function absoluteLinkUrl(url: string): string {
  const u = url.trim();
  if (!u) return u;
  if (SCHEME_RE.test(u) || /^(mailto:|tel:)/i.test(u)) return u;
  if (u.startsWith("//")) return "https:" + u;
  return "https://" + u;
}

function isImageDoc(doc: DocumentItem): boolean {
  if (doc.url) return false;
  if (doc.mime_type && doc.mime_type.startsWith("image/")) return true;
  return IMAGE_RE.test(doc.filename || "");
}

export function DocumentsSection({
  deviceUuid,
  readOnly = false,
}: {
  deviceUuid: string;
  readOnly?: boolean;
}) {
  const [docs, setDocs] = useState<DocumentItem[]>([]);
  const [showUpload, setShowUpload] = useState(false);
  const [showLink, setShowLink] = useState(false);
  const [linkUrl, setLinkUrl] = useState("");
  const [linkCaption, setLinkCaption] = useState("");
  const [uploading, setUploading] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    getDocuments(deviceUuid).then(setDocs);
  }, [deviceUuid]);

  const handleFileUpload = async (e: Event) => {
    const file = (e.target as HTMLInputElement).files?.[0];
    if (!file) return;
    setUploading(true);
    const result = await uploadDocument(deviceUuid, file);
    if (result) setDocs((prev) => [result, ...prev]);
    setUploading(false);
    setShowUpload(false);
  };

  const handleAddLink = async () => {
    if (!linkUrl) return;
    setUploading(true);
    const result = await addDocumentLink(deviceUuid, linkUrl, linkCaption || undefined);
    if (result) setDocs((prev) => [result, ...prev]);
    setLinkUrl("");
    setLinkCaption("");
    setUploading(false);
    setShowLink(false);
  };

  const handleDelete = async (docUuid: string) => {
    if (!confirm(t("common.confirm"))) return;
    const ok = await deleteDocument(docUuid);
    if (ok) setDocs((prev) => prev.filter((d) => d.uuid !== docUuid));
  };

  const isPro = hasFeature("ha_sync");
  const canEdit = isPro && !readOnly;

  // Hide completely in read-only mode when there are no documents; no point
  // showing an empty "Dokumente" section on the detail page.
  if (readOnly && docs.length === 0) return null;

  return (
    <div class="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 p-4">
      <div class="flex items-center justify-between mb-3">
        <h3 class="text-sm font-semibold text-gray-700 dark:text-gray-300">
          {t("detail.documents")}
        </h3>
        {canEdit && (
          <div class="flex gap-2">
            {/* type="button" is critical: this section is mounted inside the
                DeviceForm's <form>, where the HTML default for <button> is
                "submit". Without it, clicking "Dokument hochladen" or "Link
                hinzufügen" submits the form and bounces the user back to the
                detail view before they can pick a file (Forum-Report v2.5.3). */}
            <button
              type="button"
              onClick={() => { setShowUpload(true); setShowLink(false); }}
              class="text-xs text-[#1F4E79] dark:text-[#7ab5d6] font-medium cursor-pointer"
            >
              {t("form.uploadDocument")}
            </button>
            <button
              type="button"
              onClick={() => { setShowLink(true); setShowUpload(false); }}
              class="text-xs text-[#1F4E79] dark:text-[#7ab5d6] font-medium cursor-pointer"
            >
              {t("form.addLink")}
            </button>
          </div>
        )}
      </div>

      {showUpload && (
        <div class="mb-3">
          <input
            ref={fileRef}
            type="file"
            accept=".pdf,.doc,.docx,.txt,image/*"
            onChange={handleFileUpload}
            class="w-full text-sm text-gray-500 dark:text-gray-400 file:mr-3 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:bg-[#1F4E79] file:text-white file:cursor-pointer"
          />
          {uploading && <p class="text-xs text-gray-400 mt-1">{t("common.saving")}</p>}
        </div>
      )}

      {showLink && (
        <div class="mb-3 space-y-2">
          <input
            type="text"
            inputMode="url"
            value={linkUrl}
            onInput={(e) => setLinkUrl((e.target as HTMLInputElement).value)}
            placeholder={t("form.linkPlaceholder")}
            class="w-full px-3 py-2 bg-white dark:bg-gray-700 border border-gray-200 dark:border-gray-600 rounded-xl text-sm text-gray-800 dark:text-gray-200"
          />
          <div class="flex gap-2">
            <button
              type="button"
              onClick={handleAddLink}
              disabled={!linkUrl || uploading}
              class="px-4 py-2 rounded-lg bg-[#1F4E79] text-white text-xs font-medium cursor-pointer disabled:opacity-50"
            >
              {t("common.save")}
            </button>
            <button
              type="button"
              onClick={() => setShowLink(false)}
              class="px-4 py-2 rounded-lg border border-gray-200 dark:border-gray-600 text-xs text-gray-500 dark:text-gray-400 cursor-pointer"
            >
              {t("common.cancel")}
            </button>
          </div>
        </div>
      )}

      {docs.length === 0 && !showUpload && !showLink && (
        <p class="text-xs text-gray-400 dark:text-gray-500">—</p>
      )}

      {docs.length > 0 && (
        <div class="space-y-2">
          {docs.map((doc) => {
            const href = doc.url ? absoluteLinkUrl(doc.url) : getDocumentUrl(doc.uuid);
            const showThumb = isImageDoc(doc);
            return (
              <div key={doc.uuid} class="flex items-center justify-between py-2 border-b border-gray-50 dark:border-gray-700 last:border-b-0">
                <div class="flex items-center gap-2 min-w-0">
                  {showThumb ? (
                    <a href={href} target="_blank" rel="noopener" class="shrink-0">
                      <img
                        src={href}
                        alt={doc.caption || doc.filename}
                        class="w-10 h-10 rounded object-cover bg-gray-100 dark:bg-gray-700"
                        loading="lazy"
                      />
                    </a>
                  ) : (
                    <span class="text-gray-400 dark:text-gray-500 shrink-0">
                      {doc.url ? (
                        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101" /><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.172 13.828a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.102 1.101" /></svg>
                      ) : (
                        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" /></svg>
                      )}
                    </span>
                  )}
                  <a
                    href={href}
                    target="_blank"
                    rel="noopener"
                    class="text-sm text-[#1F4E79] dark:text-[#7ab5d6] truncate hover:underline"
                  >
                    {doc.caption || doc.filename}
                  </a>
                  {doc.file_size > 0 && (
                    <span class="text-[10px] text-gray-400 shrink-0">
                      {(doc.file_size / 1024).toFixed(0)} KB
                    </span>
                  )}
                </div>
                {canEdit && (
                  <button
                    type="button"
                    onClick={() => handleDelete(doc.uuid)}
                    class="text-red-400 hover:text-red-600 cursor-pointer shrink-0 ml-2"
                  >
                    <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                    </svg>
                  </button>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
