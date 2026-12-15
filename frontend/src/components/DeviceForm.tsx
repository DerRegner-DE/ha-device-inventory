import { useState, useRef, useMemo, useEffect } from "preact/hooks";
import { navigate } from "../utils/navigate";
import { db, type Device, type Photo } from "../db/schema";
import { apiGet, apiPost, apiPut, uploadPhoto, getPhotoUrl } from "../api/client";
import {
  DEVICE_TYPES,
  INTEGRATIONS,
  NETWORKS,
  POWER_SOURCES,
  getFloorForArea,
} from "../utils/constants";
import { AreaPicker } from "./AreaPicker";
import { useCategories } from "./CategoryManager";
import { CameraCapture } from "./CameraCapture";
import { BarcodeScanner } from "./BarcodeScanner";
import { AttachmentsSection } from "./AttachmentsSection";
import { DocumentsSection } from "./DeviceDetail";
import { t } from "../i18n";
import { useLanguage } from "../i18n";
import { hasFeature, canAddDevice } from "../license";
import { LicenseGate } from "./LicenseGate";
import { checkInventarnummer, cleanInventarnummer, suggestInventarnummer, type InventoryConflict } from "../utils/inventory";

interface DeviceFormProps {
  device?: Device;
}

function generateUUID(): string {
  if (crypto.randomUUID) return crypto.randomUUID().replace(/-/g, "");
  return Array.from(crypto.getRandomValues(new Uint8Array(16)))
    .map(b => b.toString(16).padStart(2, "0")).join("");
}

interface SectionProps {
  title: string;
  open: boolean;
  onToggle: () => void;
  children: preact.ComponentChildren;
}

function Section({ title, open, onToggle, children }: SectionProps) {
  return (
    <div class="border border-gray-200 dark:border-gray-700 rounded-xl overflow-hidden">
      <button
        type="button"
        onClick={onToggle}
        class="w-full flex items-center justify-between px-4 py-3 bg-gray-50 dark:bg-gray-800 text-sm font-medium text-gray-700 dark:text-gray-300"
      >
        {title}
        <svg
          class={`w-5 h-5 text-gray-400 transition-transform ${open ? "rotate-180" : ""}`}
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
        >
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
        </svg>
      </button>
      {open && <div class="p-4 space-y-4 dark:bg-gray-800">{children}</div>}
    </div>
  );
}

function Field({
  label,
  children,
  hint,
}: {
  label: string;
  children: preact.ComponentChildren;
  /** v3.0.0: optionaler Erklaertext unter dem Label — fuer Felder, deren
   *  Zweck sich nicht aus der Beschriftung allein erschliesst. */
  hint?: string;
}) {
  return (
    <div>
      <label class="block text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">{label}</label>
      {hint && <p class="text-[11px] text-gray-400 dark:text-gray-500 mb-1.5">{hint}</p>}
      {children}
    </div>
  );
}

const inputClass =
  "w-full px-3 py-2.5 bg-white dark:bg-gray-700 border border-gray-200 dark:border-gray-600 rounded-xl text-sm text-gray-800 dark:text-gray-200 focus:outline-none focus:ring-2 focus:ring-[#1F4E79]/30 focus:border-[#1F4E79]";

const selectClass =
  "w-full px-3 py-2.5 bg-white dark:bg-gray-700 border border-gray-200 dark:border-gray-600 rounded-xl text-sm text-gray-800 dark:text-gray-200 focus:outline-none focus:ring-2 focus:ring-[#1F4E79]/30 focus:border-[#1F4E79] appearance-none";

// v2.5.3: Bug 4 — every dropdown is sorted alphabetically by the rendered
// label, with a "catch-all" entry (Sonstiges / Other / Nicht angebunden)
// parked at the end so users can still find it in the usual place.
const OTHER_IDS = new Set(["Sonstiges", "Nicht angebunden"]);

function sortByLabel<T extends { id: string }>(
  items: T[],
  labelOf: (item: T) => string,
): T[] {
  return [...items].sort((a, b) => {
    const aOther = OTHER_IDS.has(a.id);
    const bOther = OTHER_IDS.has(b.id);
    if (aOther && !bOther) return 1;
    if (!aOther && bOther) return -1;
    return labelOf(a).localeCompare(labelOf(b), undefined, { sensitivity: "base" });
  });
}

export function DeviceForm({ device }: DeviceFormProps) {
  useLanguage();
  const isEdit = !!device;
  const categories = useCategories();
  const allCategoryIds = categories.length
    ? categories.map((c) => c.name)
    : DEVICE_TYPES.map((dt) => dt.id);

  // v2.5.3: Bug 4 — precompute alphabetically sorted dropdown option lists.
  // useMemo on the translated labels so sort order follows the active language.
  const sortedCategories = useMemo(
    () => [...categories].sort((a, b) => {
      const aOther = a.name === "Sonstiges";
      const bOther = b.name === "Sonstiges";
      if (aOther && !bOther) return 1;
      if (!aOther && bOther) return -1;
      const aL = a.label_key ? t(a.label_key) || a.name : a.name;
      const bL = b.label_key ? t(b.label_key) || b.name : b.name;
      return aL.localeCompare(bL, undefined, { sensitivity: "base" });
    }),
    [categories],
  );
  const sortedDeviceTypes = useMemo(
    () => sortByLabel(DEVICE_TYPES, (dt) => t(dt.labelKey)),
    [],
  );
  // v3.1.0 (Roadmap Nr. 14): Integration ist ein freies Feld mit
  // Vorschlagsliste. Das <select> kannte nur 36 feste Domains — bei bosch_shc,
  // fritzbox, upnp usw. blieb es leer, obwohl der Wert in der DB stand, und
  // verleitete zum Ueberschreiben. Vorgeschlagen werden die festen Eintraege
  // plus alle Integrationen, die im Bestand tatsaechlich vorkommen.
  const [knownIntegrations, setKnownIntegrations] = useState<string[]>([]);
  useEffect(() => {
    db.devices.orderBy("integration").uniqueKeys()
      .then((keys) => setKnownIntegrations(keys.map(String).filter(Boolean)))
      .catch(() => setKnownIntegrations([]));
  }, []);
  const integrationSuggestions = useMemo(() => {
    const fixed = sortByLabel(INTEGRATIONS, (i) => t(i.labelKey) || i.id);
    const fixedIds = new Set(fixed.map((i) => i.id));
    const extra = knownIntegrations
      .filter((id) => !fixedIds.has(id))
      .sort((a, b) => a.localeCompare(b, undefined, { sensitivity: "base" }))
      .map((id) => ({ id, label: id }));
    return [...fixed.map((i) => ({ id: i.id, label: t(i.labelKey) || i.id })), ...extra];
  }, [knownIntegrations]);
  const sortedNetworks = useMemo(
    () => sortByLabel(NETWORKS, (n) => t(n.labelKey)),
    [],
  );
  const sortedPowers = useMemo(
    () => sortByLabel(POWER_SOURCES, (p) => t(p.labelKey)),
    [],
  );

  const [form, setForm] = useState({
    typ: device?.typ ?? "",
    bezeichnung: device?.bezeichnung ?? "",
    modell: device?.modell ?? "",
    hersteller: device?.hersteller ?? "",
    standort_area_id: device?.standort_area_id ?? "",
    standort_name: device?.standort_name ?? "",
    seriennummer: device?.seriennummer ?? "",
    mac_adresse: device?.mac_adresse ?? "",
    ip_adresse: device?.ip_adresse ?? "",
    firmware: device?.firmware ?? "",
    integration: device?.integration ?? "",
    stromversorgung: device?.stromversorgung ?? "",
    netzwerk: device?.netzwerk ?? "",
    anschaffungsdatum: device?.anschaffungsdatum ?? "",
    garantie_bis: device?.garantie_bis ?? "",
    funktion: device?.funktion ?? "",
    anmerkungen: device?.anmerkungen ?? "",
    ha_entity_id: device?.ha_entity_id ?? "",
    ha_device_id: device?.ha_device_id ?? "",
    ain_artikelnr: device?.ain_artikelnr ?? "",
    standort_floor_id: device?.standort_floor_id ?? "",
    external_url: device?.external_url ?? "",
    ohne_ha: device?.ohne_ha ?? "",
    ohne_ha_hinweis: device?.ohne_ha_hinweis ?? "",
    schalter_gebrueckt: device?.schalter_gebrueckt ?? "",
    schalter_gebrueckt_hinweis: device?.schalter_gebrueckt_hinweis ?? "",
    fest_verbaut: device?.fest_verbaut ?? "",
    inventarnummer: device?.inventarnummer ?? "",
  });
  // v3.2.0 (Forum #93): Haken "Sachgesamtheit" und Konflikte der Pruefung
  const [sachgesamtheit, setSachgesamtheit] = useState(device?.sachgesamtheit === "yes");
  const [invConflicts, setInvConflicts] = useState<InventoryConflict[]>([]);
  // v3.2.0: Inventarnummer ist Pro (gleiches Merkmal wie die Uebergabe-Felder).
  // Ohne Pro bleibt es bei der laufenden Standard-Nummerierung; vorhandene
  // Nummern bleiben sichtbar, werden aber weder geprueft noch gesendet.
  const invPro = hasFeature("ha_sync");

  const [sections, setSections] = useState({
    basic: true,
    location: true,
    network: false,
    details: false,
    ha: false,
    notes: true,  // v2.5.0: open by default — forum feedback. Notes turned
                   // out to be the key use-case for Nachlass/Versicherungs-Doku
                   // but were hidden behind a collapsed section nobody expanded.
  });

  const [photoBlob, setPhotoBlob] = useState<Blob | null>(null);
  const [showCamera, setShowCamera] = useState(false);
  const [showScanner, setShowScanner] = useState(false);
  const [saving, setSaving] = useState(false);
  const directFileRef = useRef<HTMLInputElement>(null);
  const isMobile = "ontouchstart" in window || navigator.maxTouchPoints > 0;

  // GH #18: "Sonstiges"-Custom-Type-Input verlor Focus nach erstem Zeichen.
  // Vorher hing die render-condition am form.typ-Wert — sobald getippt wurde,
  // wechselte typ vom Sentinel "Sonstiges" auf den Buchstaben, condition wurde
  // false, input unmounted und beim nächsten render neu gemountet ohne Focus.
  // Lösung: getrennter Schalter, der nicht vom Tippen abhängt.
  const [isCustomType, setIsCustomType] = useState(() => {
    const initial = device?.typ ?? "";
    if (!initial) return false;
    const fallback = DEVICE_TYPES.map((dt) => dt.id);
    return !fallback.includes(initial);
  });
  useEffect(() => {
    if (categories.length > 0 && form.typ && !allCategoryIds.includes(form.typ)) {
      setIsCustomType(true);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [categories.length]);

  // v2.6.0 (Forum-Nachtrag): wenn dieses Gerät Untergeräte hat
  // (Shelly 2PM, Tuya-Hub usw.), bekommt die Edit-Form unten einen Toggle
  // "Auch auf Untergeräte anwenden". Bei Speichern werden dann genau die
  // Felder, die laut Forum sinnvoll vererbt werden ("Anleitung, Garantie,
  // Stromversorgung etc."), per Bulk-Update auf die Children gespiegelt.
  // Default off — der User entscheidet, weil der Use-Case "Kanal-A hat
  // andere Seriennummer als Kanal-B" weiter funktionieren muss.
  const [childUuids, setChildUuids] = useState<string[]>([]);
  const [applyToChildren, setApplyToChildren] = useState(false);
  useEffect(() => {
    if (!isEdit || !device?.uuid) return;
    apiGet<{ children: { uuid: string }[] }>(`/devices/${device.uuid}/children`)
      .then((r) => setChildUuids((r?.children || []).map((c) => c.uuid)))
      .catch(() => setChildUuids([]));
  }, [isEdit, device?.uuid]);

  const toggleSection = (key: keyof typeof sections) => {
    setSections((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const updateField = (field: string, value: string) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  // v3.2.1 (Forum #93): naechste freie Inventarnummer eintragen.
  const [suggesting, setSuggesting] = useState(false);
  const fillNextNumber = async () => {
    setSuggesting(true);
    try {
      updateField("inventarnummer", await suggestInventarnummer(form.inventarnummer, device?.uuid));
      setInvConflicts([]);
    } finally {
      setSuggesting(false);
    }
  };

  const handleScan = (data: string) => {
    setShowScanner(false);
    const networkFields = ["mac_adresse", "ip_adresse"];
    const detailFields = ["seriennummer", "modell", "hersteller", "ain_artikelnr"];
    let filledFields: string[] = [];

    // Try pipe-separated format: bezeichnung|hersteller|ip|seriennummer
    if (data.includes("|")) {
      const parts = data.split("|");
      const updates: Partial<typeof form> = {};
      for (const part of parts) {
        const trimmed = part.trim();
        // Named field: key:value
        const kvMatch = trimmed.match(/^(SN|MAC|IP|MODEL|MFG):(.+)$/i);
        if (kvMatch) {
          const key = kvMatch[1].toUpperCase();
          const val = kvMatch[2].trim();
          if (key === "SN") { updates.seriennummer = val; filledFields.push("seriennummer"); }
          else if (key === "MAC") { updates.mac_adresse = val; filledFields.push("mac_adresse"); }
          else if (key === "IP") { updates.ip_adresse = val; filledFields.push("ip_adresse"); }
          else if (key === "MODEL") { updates.modell = val; filledFields.push("modell"); }
          else if (key === "MFG") { updates.hersteller = val; filledFields.push("hersteller"); }
        }
      }
      // Unnamed fields: positional (bezeichnung, hersteller, ip, seriennummer)
      const unnamed = parts.filter(p => !p.includes(":")).map(p => p.trim());
      if (unnamed[0] && !form.bezeichnung && !updates.bezeichnung) { updates.bezeichnung = unnamed[0]; filledFields.push("bezeichnung"); }
      if (unnamed[1] && !form.hersteller && !updates.hersteller) { updates.hersteller = unnamed[1]; filledFields.push("hersteller"); }
      if (unnamed[2] && !form.ip_adresse && !updates.ip_adresse) { updates.ip_adresse = unnamed[2]; filledFields.push("ip_adresse"); }
      if (unnamed[3] && !form.seriennummer && !updates.seriennummer) { updates.seriennummer = unnamed[3]; filledFields.push("seriennummer"); }
      setForm(prev => ({ ...prev, ...updates }));
    } else {
      // MAC address pattern
      const macMatch = data.match(/([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}/);
      if (macMatch) {
        updateField("mac_adresse", macMatch[0]);
        filledFields.push("mac_adresse");
      } else if (!form.seriennummer) {
        // Fallback: use as serial number
        updateField("seriennummer", data);
        filledFields.push("seriennummer");
      }
    }

    // Auto-expand sections that contain filled fields
    const expandSections: Partial<typeof sections> = {};
    if (filledFields.some(f => networkFields.includes(f))) expandSections.network = true;
    if (filledFields.some(f => detailFields.includes(f))) expandSections.details = true;
    if (filledFields.some(f => f === "bezeichnung")) expandSections.basic = true;
    if (Object.keys(expandSections).length > 0) {
      setSections(prev => ({ ...prev, ...expandSections }));
    }
  };

  const handleSubmit = async (e: Event) => {
    e.preventDefault();
    if (!form.typ || !form.bezeichnung) return;

    // Check device limit for Free tier (only when creating, not editing)
    if (!isEdit) {
      const count = await db.devices.count();
      if (!canAddDevice(count)) {
        alert(t("license.deviceLimitReached", { limit: 50 }));
        return;
      }
    }

    setSaving(true);

    // v3.2.0 (Forum #93): doppelte Inventarnummer vor dem Speichern abfangen.
    // Der Server lehnt nicht ab (Offline-Warteschlange), deshalb hier.
    const invNr = cleanInventarnummer(form.inventarnummer);
    if (invPro && invNr) {
      const conflicts = await checkInventarnummer(invNr, sachgesamtheit, device?.uuid);
      if (conflicts.length > 0) {
        setInvConflicts(conflicts);
        setSections((prev) => ({ ...prev, basic: true }));
        setSaving(false);
        // Box-Test 13.12.2026: der Speichern-Knopf sitzt am Seitenende, die
        // Meldung beim Feld ganz oben -- ohne Sprung sah es aus, als passiere
        // nichts. Erst nach dem Rendern scrollen (Abschnitt klappt ggf. auf).
        setTimeout(() => {
          document.getElementById("inv-conflict")?.scrollIntoView({ behavior: "smooth", block: "center" });
        }, 50);
        return;
      }
    }
    setInvConflicts([]);

    const now = new Date().toISOString();
    const uuid = device?.uuid ?? generateUUID();

    const deviceData: Device = {
      uuid,
      typ: form.typ,
      bezeichnung: form.bezeichnung,
      modell: form.modell || undefined,
      hersteller: form.hersteller || undefined,
      standort_area_id: form.standort_area_id || undefined,
      standort_name: form.standort_name || undefined,
      seriennummer: form.seriennummer || undefined,
      mac_adresse: form.mac_adresse || undefined,
      ip_adresse: form.ip_adresse || undefined,
      firmware: form.firmware || undefined,
      integration: form.integration || undefined,
      stromversorgung: form.stromversorgung || undefined,
      netzwerk: form.netzwerk || undefined,
      anschaffungsdatum: form.anschaffungsdatum || undefined,
      garantie_bis: form.garantie_bis || undefined,
      funktion: form.funktion || undefined,
      anmerkungen: form.anmerkungen || undefined,
      ha_entity_id: form.ha_entity_id || undefined,
      ha_device_id: form.ha_device_id || undefined,
      ain_artikelnr: form.ain_artikelnr || undefined,
      standort_floor_id: form.standort_floor_id || undefined,
      external_url: form.external_url || undefined,
      ohne_ha: (form.ohne_ha as "yes" | "no" | "") || undefined,
      ohne_ha_hinweis: form.ohne_ha_hinweis || undefined,
      schalter_gebrueckt: (form.schalter_gebrueckt as "yes" | "no" | "") || undefined,
      schalter_gebrueckt_hinweis: form.schalter_gebrueckt_hinweis || undefined,
      fest_verbaut: (form.fest_verbaut as "yes" | "no" | "") || undefined,
      // v3.2.0: bewusst null statt undefined -- undefined faellt beim
      // Versand weg, dann bliebe eine geloeschte Nummer bzw. ein entfernter
      // Haken auf dem Server stehen.
      ...(invPro
        ? { inventarnummer: invNr || null, sachgesamtheit: sachgesamtheit ? "yes" as const : null }
        : {}),
      created_at: device?.created_at ?? now,
      updated_at: now,
      sync_version: (device?.sync_version ?? 0) + 1,
    };

    // v3.2.0: Beim Bearbeiten geleerte Felder als ``null`` senden. Mit
    // ``undefined`` fielen sie beim Versand (JSON) weg, das Backend
    // (``exclude_unset``) liess den alten Wert stehen: lokal leer, auf dem
    // Server, im Export und in HA weiter der alte Wert -- nach "Cache leeren"
    // war er wieder da. Nur Felder, die vorher einen Wert hatten; unveraenderte
    // leere Felder bleiben weg und erzeugen keinen Verlaufseintrag.
    if (isEdit && device) {
      for (const key of Object.keys(form) as (keyof typeof form)[]) {
        if (key === "typ" || key === "bezeichnung") continue;
        if (key === "inventarnummer" && !invPro) continue;
        const before = (device as any)[key];
        const now = (deviceData as any)[key];
        if ((now === undefined || now === "") && before !== undefined && before !== null && before !== "") {
          (deviceData as any)[key] = null;
        }
      }
    }

    // ``put()`` ersetzt den lokalen Datensatz vollstaendig. ``deviceData`` wird
    // oben Feld fuer Feld aufgebaut und kennt ``parent_uuid``, ``reviewed``,
    // ``nr`` und ``photos`` nicht — ohne den Spread waeren sie nach jedem
    // Bearbeiten lokal weg. Zurueck kamen sie auch nicht: ``syncFromServer()``
    // schreibt den Server-Datensatz nur bei hoeherer ``sync_version``, und
    // Formular wie Backend zaehlen beide auf N+1. Der Verlust blieb also bis
    // zum naechsten "Cache leeren". An die API geht weiterhin nur
    // ``deviceData`` — der Server hat die fehlenden Felder ohnehin korrekt.
    await db.devices.put({ ...(device ?? {}), ...deviceData } as Device);

    if (isEdit) {
      await apiPut(`/devices/${uuid}`, deviceData, "device", uuid);
    } else {
      await apiPost("/devices", deviceData, "device", uuid);
    }

    // v2.6.0: optional bulk-update on this device's children. Only the
    // fields that genuinely make sense to inherit are propagated — name,
    // serial, MAC, IP, HA-IDs, and location stay per-channel.
    if (isEdit && applyToChildren && childUuids.length > 0) {
      const inheritedUpdates: Record<string, unknown> = {};
      const inheritFields = [
        "hersteller",
        "anschaffungsdatum",
        "garantie_bis",
        "stromversorgung",
        "ain_artikelnr",
      ] as const;
      for (const f of inheritFields) {
        const v = (deviceData as any)[f];
        if (v !== undefined && v !== null && v !== "") {
          inheritedUpdates[f] = v;
        }
      }
      if (Object.keys(inheritedUpdates).length > 0) {
        try {
          await apiPut("/devices/bulk/update", {
            uuids: childUuids,
            updates: inheritedUpdates,
          });
        } catch {
          // Silent — main save succeeded; an inherit failure shouldn't
          // block the user's primary action.
        }
      }
    }

    if (photoBlob) {
      // Upload to server first
      const serverPhoto = await uploadPhoto(uuid, photoBlob, true);

      // Store locally with URL for cross-device access
      const photo: Photo = {
        uuid: serverPhoto?.uuid || generateUUID(),
        device_uuid: uuid,
        blob: photoBlob,
        url: serverPhoto ? getPhotoUrl(serverPhoto.uuid) : undefined,
        is_primary: true,
        created_at: now,
      };
      await db.photos.put(photo);
    }

    setSaving(false);
    navigate(`/devices/${uuid}`);
  };

  return (
    <div class="relative" style="min-height: 100vh;">
      {showCamera && (
        <CameraCapture
          onCapture={(blob) => {
            setPhotoBlob(blob);
            setShowCamera(false);
          }}
          onClose={() => setShowCamera(false)}
        />
      )}
      {showScanner && (
        <BarcodeScanner onScan={handleScan} onClose={() => setShowScanner(false)} />
      )}
      <form onSubmit={handleSubmit} class="p-4 space-y-4 pb-8">
        <div class="flex items-center justify-between">
          <h2 class="text-lg font-semibold text-gray-800 dark:text-gray-100">
            {isEdit ? t("form.editDevice") : t("form.newDevice")}
          </h2>
          <div class="flex gap-2">
            <input
              ref={directFileRef}
              type="file"
              accept="image/*"
              class="hidden"
              onChange={(e) => {
                const file = (e.target as HTMLInputElement).files?.[0];
                if (file) setPhotoBlob(file);
              }}
            />
            {hasFeature("camera") && (
              <button
                type="button"
                onClick={() => {
                  setShowCamera(true);
                }}
                class="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600 cursor-pointer"
                title={t("form.photoTitle")}
              >
                <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z" />
                  <circle cx="12" cy="13" r="3" stroke="currentColor" stroke-width="2" />
                </svg>
              </button>
            )}
            {!hasFeature("camera") && (
              <button
                type="button"
                class="p-2 rounded-lg bg-gray-50 text-gray-300 cursor-not-allowed"
                title={t("license.feature.camera") + " (Pro)"}
                disabled
              >
                <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z" />
                  <circle cx="12" cy="13" r="3" stroke="currentColor" stroke-width="2" />
                </svg>
              </button>
            )}
            {hasFeature("barcode") && (
              <button
                type="button"
                onClick={() => setShowScanner(true)}
                class="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600 cursor-pointer"
                title={t("form.scanTitle")}
              >
                <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v1m6 11h2m-6 0h-2v4m0-11v3m0 0h.01M12 12h4.01M16 20h4M4 12h4m12 0h.01M5 8h2a1 1 0 001-1V5a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1zm12 0h2a1 1 0 001-1V5a1 1 0 00-1-1h-2a1 1 0 00-1 1v2a1 1 0 001 1zM5 20h2a1 1 0 001-1v-2a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1z" />
                </svg>
              </button>
            )}
            {!hasFeature("barcode") && (
              <button
                type="button"
                class="p-2 rounded-lg bg-gray-50 text-gray-300 cursor-not-allowed"
                title={t("license.feature.barcode") + " (Pro)"}
                disabled
              >
                <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v1m6 11h2m-6 0h-2v4m0-11v3m0 0h.01M12 12h4.01M16 20h4M4 12h4m12 0h.01M5 8h2a1 1 0 001-1V5a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1zm12 0h2a1 1 0 001-1V5a1 1 0 00-1-1h-2a1 1 0 00-1 1v2a1 1 0 001 1zM5 20h2a1 1 0 001-1v-2a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1z" />
                </svg>
              </button>
            )}
          </div>
        </div>

        {photoBlob && (
          <div class="relative">
            <img
              src={URL.createObjectURL(photoBlob)}
              alt={t("common.photo")}
              class="w-full max-h-64 object-contain rounded-xl bg-gray-100 dark:bg-gray-800"
            />
            <button
              type="button"
              onClick={() => setPhotoBlob(null)}
              class="absolute top-2 right-2 p-1 rounded-full bg-black/50 text-white"
            >
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        )}

        <Section title={t("form.sectionBasic")} open={sections.basic} onToggle={() => toggleSection("basic")}>
          <Field label={t("form.deviceType")}>
            <select
              value={isCustomType ? "Sonstiges" : (allCategoryIds.includes(form.typ) ? form.typ : "")}
              onChange={(e) => {
                const v = (e.target as HTMLSelectElement).value;
                if (v === "Sonstiges") {
                  setIsCustomType(true);
                  updateField("typ", "");
                } else {
                  setIsCustomType(false);
                  updateField("typ", v);
                }
              }}
              class={selectClass}
              required
            >
              <option value="">{t("form.selectType")}</option>
              {sortedCategories.map((c) => (
                <option key={c.id} value={c.name}>
                  {c.label_key ? t(c.label_key) : c.name}
                </option>
              ))}
              {/* Back-compat: keep static types visible if backend hasn't seeded yet */}
              {categories.length === 0 && sortedDeviceTypes.map((dt) => (
                <option key={dt.id} value={dt.id}>{t(dt.labelKey)}</option>
              ))}
            </select>
            {isCustomType && (
              <input
                type="text"
                value={form.typ}
                onInput={(e) => updateField("typ", (e.target as HTMLInputElement).value)}
                class={inputClass + " mt-2"}
                placeholder="z.B. Wallbox, NAS, Wetterstation..."
                autoFocus
              />
            )}
          </Field>
          <Field label={t("form.name")}>
            <input
              type="text"
              value={form.bezeichnung}
              onInput={(e) => updateField("bezeichnung", (e.target as HTMLInputElement).value)}
              class={inputClass}
              placeholder={t("form.namePlaceholder")}
              required
            />
          </Field>
          {/* v3.2.0 (Forum #93): eigene Inventarnummer, z. B. vom Labeldrucker. Pro. */}
          <fieldset disabled={!invPro} class="p-0 border-0 min-w-0">
          <Field label={t("form.inventoryNumber") + (invPro ? "" : " (Pro)")} hint={invPro ? t("form.inventoryNumberHint") : t("form.inventoryNumberPro")}>
            <div class="flex flex-wrap gap-2">
              <div class="flex-1 min-w-[9rem]">
                <input
                  type="text"
                  inputMode="text"
                  value={form.inventarnummer}
                  onInput={(e) => {
                    updateField("inventarnummer", (e.target as HTMLInputElement).value);
                    if (invConflicts.length) setInvConflicts([]);
                  }}
                  class={inputClass + (invConflicts.length ? " border-red-400 dark:border-red-500" : "")}
                  placeholder={t("form.inventoryNumberPlaceholder")}
                />
              </div>
              {invPro && (
                <button
                  type="button"
                  onClick={fillNextNumber}
                  disabled={suggesting}
                  title={t("form.inventoryNumberNextTitle")}
                  class="px-3 py-2.5 rounded-xl text-sm bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-200 hover:bg-gray-200 dark:hover:bg-gray-600 cursor-pointer disabled:opacity-50"
                >
                  {t("form.inventoryNumberNext")}
                </button>
              )}
            </div>
            <label class="flex items-start gap-2 mt-2 text-sm text-gray-700 dark:text-gray-300 cursor-pointer">
              <input
                type="checkbox"
                checked={sachgesamtheit}
                onChange={(e) => {
                  setSachgesamtheit((e.target as HTMLInputElement).checked);
                  if (invConflicts.length) setInvConflicts([]);
                }}
                class="mt-0.5"
              />
              <span>
                {t("form.assetGroup")}
                <span class="block text-[11px] text-gray-400 dark:text-gray-500">{t("form.assetGroupHint")}</span>
              </span>
            </label>
            {invConflicts.length > 0 && (
              <div id="inv-conflict" class="mt-2 p-2.5 rounded-lg bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800 text-xs text-red-700 dark:text-red-300" role="alert">
                <p class="font-medium">{t("form.inventoryNumberTaken", { nummer: cleanInventarnummer(form.inventarnummer) })}</p>
                <ul class="list-disc ml-4 mt-1">
                  {invConflicts.map((c) => (
                    <li key={c.uuid}>
                      {c.bezeichnung}{c.standort_name ? ` (${c.standort_name})` : ""}
                      {c.sachgesamtheit === "yes" ? ` – ${t("form.assetGroup")}` : ""}
                    </li>
                  ))}
                </ul>
                <p class="mt-1">{t("form.inventoryNumberTakenHint")}</p>
              </div>
            )}
          </Field>
          </fieldset>
          <Field label={t("form.model")}>
            <input
              type="text"
              value={form.modell}
              onInput={(e) => updateField("modell", (e.target as HTMLInputElement).value)}
              class={inputClass}
              placeholder={t("form.modelPlaceholder")}
            />
          </Field>
          <Field label={t("form.manufacturer")}>
            <input
              type="text"
              value={form.hersteller}
              onInput={(e) => updateField("hersteller", (e.target as HTMLInputElement).value)}
              class={inputClass}
              placeholder={t("form.manufacturerPlaceholder")}
            />
          </Field>
          {/* v3.1.0 (Roadmap Nr. 13): Firmware gehoert zum Geraet, nicht zu
              "Netzwerk & Strom". */}
          <Field label={t("form.firmware")}>
            <input
              type="text"
              value={form.firmware}
              onInput={(e) => updateField("firmware", (e.target as HTMLInputElement).value)}
              class={inputClass}
            />
          </Field>
        </Section>

        <Section title={t("form.sectionLocation")} open={sections.location} onToggle={() => toggleSection("location")}>
          <Field label={t("form.area")}>
            <AreaPicker
              value={form.standort_area_id}
              onChange={(id, name) => {
                updateField("standort_area_id", id);
                updateField("standort_name", name);
                const floor = getFloorForArea(id);
                updateField("standort_floor_id", floor?.id ?? "");
              }}
            />
          </Field>
        </Section>

        <Section title={t("form.sectionNetwork")} open={sections.network} onToggle={() => toggleSection("network")}>
          <Field label={t("form.network")}>
            <select
              value={form.netzwerk}
              onChange={(e) => updateField("netzwerk", (e.target as HTMLSelectElement).value)}
              class={selectClass}
            >
              <option value="">{t("form.selectNetwork")}</option>
              {sortedNetworks.map((n) => (
                <option key={n.id} value={n.id}>{t(n.labelKey)}</option>
              ))}
            </select>
          </Field>
          <Field label={t("form.power")}>
            <select
              value={form.stromversorgung}
              onChange={(e) => updateField("stromversorgung", (e.target as HTMLSelectElement).value)}
              class={selectClass}
            >
              <option value="">{t("form.selectPower")}</option>
              {sortedPowers.map((p) => (
                <option key={p.id} value={p.id}>{t(p.labelKey)}</option>
              ))}
            </select>
          </Field>
          <Field label={t("form.ip")}>
            <input
              type="text"
              value={form.ip_adresse}
              onInput={(e) => updateField("ip_adresse", (e.target as HTMLInputElement).value)}
              class={inputClass}
              placeholder={t("form.ipPlaceholder")}
            />
          </Field>
          <Field label={t("form.mac")}>
            <input
              type="text"
              value={form.mac_adresse}
              onInput={(e) => updateField("mac_adresse", (e.target as HTMLInputElement).value)}
              class={inputClass}
              placeholder={t("form.macPlaceholder")}
            />
          </Field>
        </Section>

        <Section title={t("form.sectionDetails")} open={sections.details} onToggle={() => toggleSection("details")}>
          <Field label={t("form.serial")}>
            <input
              type="text"
              value={form.seriennummer}
              onInput={(e) => updateField("seriennummer", (e.target as HTMLInputElement).value)}
              class={inputClass}
            />
          </Field>
          <Field label={t("form.ain")}>
            <input
              type="text"
              value={form.ain_artikelnr}
              onInput={(e) => updateField("ain_artikelnr", (e.target as HTMLInputElement).value)}
              class={inputClass}
              placeholder={t("form.ainPlaceholder")}
            />
          </Field>
          <Field label={t("form.purchaseDate")}>
            <input
              type="date"
              value={form.anschaffungsdatum}
              onInput={(e) => updateField("anschaffungsdatum", (e.target as HTMLInputElement).value)}
              class={inputClass}
            />
          </Field>
          <Field label={t("form.warrantyUntil")}>
            <input
              type="date"
              value={form.garantie_bis}
              onInput={(e) => updateField("garantie_bis", (e.target as HTMLInputElement).value)}
              class={inputClass}
            />
          </Field>
        </Section>

        <Section title={t("form.sectionHA")} open={sections.ha} onToggle={() => toggleSection("ha")}>
          {/* v3.1.0 (Roadmap Nr. 13/14): Integration in der HA-Sektion, als
              freies Feld mit Vorschlagsliste statt festem <select>. */}
          <Field label={t("form.integration")}>
            <input
              type="text"
              list="gv-integration-suggestions"
              value={form.integration}
              onInput={(e) => updateField("integration", (e.target as HTMLInputElement).value)}
              class={inputClass}
              placeholder={t("form.selectIntegration")}
              autoComplete="off"
            />
            <datalist id="gv-integration-suggestions">
              {integrationSuggestions.map((i) => (
                <option key={i.id} value={i.id}>{i.label !== i.id ? i.label : ""}</option>
              ))}
            </datalist>
          </Field>
          <Field label={t("form.entityId")}>
            <input
              type="text"
              value={form.ha_entity_id}
              onInput={(e) => updateField("ha_entity_id", (e.target as HTMLInputElement).value)}
              class={inputClass}
              placeholder={t("form.entityIdPlaceholder")}
            />
          </Field>
          <Field label={t("form.deviceId")}>
            <input
              type="text"
              value={form.ha_device_id}
              onInput={(e) => updateField("ha_device_id", (e.target as HTMLInputElement).value)}
              class={inputClass}
            />
          </Field>
        </Section>

        <Section title={t("form.sectionNotes")} open={sections.notes} onToggle={() => toggleSection("notes")}>
          <Field label={t("form.function")}>
            <textarea
              value={form.funktion}
              onInput={(e) => updateField("funktion", (e.target as HTMLTextAreaElement).value)}
              class={inputClass + " resize-none"}
              rows={2}
              placeholder={t("form.functionPlaceholder")}
            />
          </Field>
          <Field label={t("form.notes")}>
            <textarea
              value={form.anmerkungen}
              onInput={(e) => updateField("anmerkungen", (e.target as HTMLTextAreaElement).value)}
              class={inputClass + " resize-y"}
              rows={5}
              placeholder={t("form.notesPlaceholderV250")}
            />
          </Field>

          {/* v3.0.0: Uebergabe-Doku. Beide Felder zielen auf den Fall, den das
              Forum immer wieder beschreibt: Jemand anderes steht spaeter vor
              der Anlage — Angehoerige, Elektriker, Kaeufer.
              v3.1.0: Pro (README/Lizenzseite); vorhandene Werte bleiben sichtbar. */}
          <fieldset disabled={!hasFeature("ha_sync")} class="space-y-4 m-0 p-0 border-0 min-w-0">
          {!hasFeature("ha_sync") && (
            <p class="text-xs text-amber-600 dark:text-amber-400">{t("form.handoverPro")}</p>
          )}
          <Field label={t("form.withoutHa")} hint={t("form.withoutHaHint")}>
            <select
              value={form.ohne_ha}
              onChange={(e) => updateField("ohne_ha", (e.target as HTMLSelectElement).value)}
              class={inputClass}
            >
              <option value="">{t("form.withoutHaUnknown")}</option>
              <option value="yes">{t("form.withoutHaYes")}</option>
              <option value="no">{t("form.withoutHaNo")}</option>
            </select>
          </Field>
          {form.ohne_ha && (
            <Field label={t("form.withoutHaNote")}>
              <textarea
                value={form.ohne_ha_hinweis}
                onInput={(e) => updateField("ohne_ha_hinweis", (e.target as HTMLTextAreaElement).value)}
                class={inputClass + " resize-none"}
                rows={2}
                placeholder={t("form.withoutHaNotePlaceholder")}
              />
            </Field>
          )}
          {/* v3.1.0 (Roadmap Nr. 19, Forum 92177): ueberbrueckter Wandschalter.
              Der Freitext muss auch den Fall "Aktor-Einstellung" tragen
              (Shelly detached), nicht nur die Klemme in der Dose. */}
          <Field label={t("form.bridgedSwitch")} hint={t("form.bridgedSwitchHint")}>
            <select
              value={form.schalter_gebrueckt}
              onChange={(e) => updateField("schalter_gebrueckt", (e.target as HTMLSelectElement).value)}
              class={inputClass}
            >
              <option value="">{t("form.bridgedSwitchUnknown")}</option>
              <option value="yes">{t("form.bridgedSwitchYes")}</option>
              <option value="no">{t("form.bridgedSwitchNo")}</option>
            </select>
          </Field>
          {form.schalter_gebrueckt && (
            <Field label={t("form.bridgedSwitchNote")}>
              <textarea
                value={form.schalter_gebrueckt_hinweis}
                onInput={(e) => updateField("schalter_gebrueckt_hinweis", (e.target as HTMLTextAreaElement).value)}
                class={inputClass + " resize-none"}
                rows={2}
                placeholder={t("form.bridgedSwitchNotePlaceholder")}
              />
            </Field>
          )}
          {/* v3.2.0 (Roadmap Nr. 26): fest verbaut -- bleibt beim Auszug im
              Haus, der Ausbau ist Elektrikerarbeit. Beim HA-Import aus dem
              Geraetetyp vorbelegt, hier jederzeit aenderbar. */}
          <Field label={t("form.hardwired")} hint={t("form.hardwiredHint")}>
            <select
              value={form.fest_verbaut}
              onChange={(e) => updateField("fest_verbaut", (e.target as HTMLSelectElement).value)}
              class={inputClass}
            >
              <option value="">{t("form.hardwiredUnknown")}</option>
              <option value="yes">{t("form.hardwiredYes")}</option>
              <option value="no">{t("form.hardwiredNo")}</option>
            </select>
          </Field>
          <Field label={t("form.externalUrl")} hint={t("form.externalUrlHint")}>
            <input
              type="text"
              inputMode="url"
              value={form.external_url}
              onInput={(e) => updateField("external_url", (e.target as HTMLInputElement).value)}
              class={inputClass}
              placeholder={t("form.externalUrlPlaceholder")}
            />
          </Field>
          </fieldset>
        </Section>

        {/* v2.5.3: Bug 6 — installation photos + documents live in the edit
            form so all mutating actions are in one place. In view mode they
            appear read-only on DeviceDetail. */}
        {isEdit && device?.uuid && (
          <div class="space-y-3">
            <AttachmentsSection deviceUuid={device.uuid} locked={!hasFeature("ha_sync")} />
            <DocumentsSection deviceUuid={device.uuid} />
          </div>
        )}

        {/* v2.6.0 (Forum-Nachtrag): nur sichtbar wenn dieses Device
            ein Parent mit mind. einem Untergerät ist. Vererbt beim Speichern
            Hersteller, Anschaffungsdatum, Garantie, Stromversorgung und
            AIN-Artikelnummer auf alle Children. */}
        {isEdit && childUuids.length > 0 && (
          <div class="border border-gray-200 dark:border-gray-700 rounded-xl p-3 bg-gray-50 dark:bg-gray-800/50">
            <label class="flex items-start gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={applyToChildren}
                onChange={(e) =>
                  setApplyToChildren((e.target as HTMLInputElement).checked)
                }
                class="mt-0.5 w-4 h-4 accent-[#1F4E79]"
              />
              <span class="text-xs text-gray-600 dark:text-gray-300">
                <span class="font-medium block mb-0.5">
                  {t("form.applyToChildren", { count: childUuids.length })}
                </span>
                <span class="text-gray-400 dark:text-gray-500">
                  {t("form.applyToChildrenHint")}
                </span>
              </span>
            </label>
          </div>
        )}

        <div class="flex gap-3 pt-2 pb-6">
          <button
            type="button"
            onClick={() => history.back()}
            class="flex-1 py-3 rounded-xl border border-gray-200 dark:border-gray-600 text-sm font-medium text-gray-600 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer"
          >
            {t("common.cancel")}
          </button>
          <button
            type="submit"
            disabled={saving || !form.typ || !form.bezeichnung}
            class="flex-1 py-3 rounded-xl bg-[#1F4E79] text-white text-sm font-medium hover:bg-[#1a4268] disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {saving ? t("common.saving") : isEdit ? t("common.update") : t("common.save")}
          </button>
        </div>
      </form>
    </div>
  );
}
