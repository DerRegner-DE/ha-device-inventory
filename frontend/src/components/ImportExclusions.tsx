import { useState, useEffect } from "preact/hooks";
import { apiGet, apiPost } from "../api/client";
import { t, getLanguage } from "../i18n";

interface Exclusion {
  ha_device_id: string;
  device_uuid: string | null;
  bezeichnung: string | null;
  reason: "trash" | "deleted" | "declined";
  created_at: string;
}

interface Props {
  /** Ohne Pro nur ansehen, nicht aufheben (wie der Import selbst). */
  canEdit: boolean;
  /** Aendert sich nach jedem Import, damit die Liste neu laedt. */
  reloadKey: number;
}

/**
 * v3.2.0 (Roadmap Nr. 32, GitHub #28): Liste "Vom Import ausgeschlossen".
 *
 * Geraete im Papierkorb lassen sich hier nicht aufheben -- sie werden dort
 * wiederhergestellt, sonst stuenden sie nach dem naechsten Import doppelt da
 * (der Server lehnt das ebenfalls ab).
 */
export function ImportExclusions({ canEdit, reloadKey }: Props) {
  const [items, setItems] = useState<Exclusion[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [busy, setBusy] = useState(false);
  const [confirmAll, setConfirmAll] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const load = async () => {
    const res = await apiGet<{ items: Exclusion[] }>("/ha/import-exclusions");
    if (res) {
      setItems(res.items);
      setFailed(false);
    } else setFailed(true);
  };

  useEffect(() => {
    load();
  }, [reloadKey]);

  const lift = async (ids: string[] | null) => {
    setBusy(true);
    setMessage(null);
    const res = await apiPost<{ lifted: number }>("/ha/import-exclusions/lift", { ha_device_ids: ids });
    setMessage(res ? t("exclusions.lifted", { count: res.lifted }) : t("exclusions.liftFailed"));
    setConfirmAll(false);
    await load();
    setBusy(false);
  };

  const liftable = (items || []).filter((i) => i.reason !== "trash");
  const date = (iso: string) => {
    const d = new Date(iso.replace(" ", "T") + (iso.includes("Z") || iso.includes("+") ? "" : "Z"));
    return isNaN(d.getTime()) ? iso : d.toLocaleDateString(getLanguage());
  };

  return (
    // Bei jedem Aufklappen neu laden: Wiederherstellen aus dem Papierkorb
    // oder endgueltiges Loeschen aendern die Liste ausserhalb dieses Abschnitts.
    <details
      class="mt-3 text-xs"
      data-testid="import-exclusions"
      onToggle={(e) => {
        if ((e.currentTarget as HTMLDetailsElement).open) load();
      }}
    >
      <summary class="cursor-pointer select-none text-gray-600 dark:text-gray-300">
        {t("exclusions.title", { count: items ? items.length : "…" })}
      </summary>
      <div class="mt-2">
        <p class="text-gray-400 mb-2">{t("exclusions.desc")}</p>
        {failed && <p class="text-red-500">{t("exclusions.loadFailed")}</p>}
        {items && items.length === 0 && <p class="text-gray-500">{t("exclusions.empty")}</p>}
        {items && items.length > 0 && (
          <ul class="divide-y divide-gray-100 dark:divide-gray-700 border border-gray-100 dark:border-gray-700 rounded-lg">
            {items.map((i) => (
              <li key={i.ha_device_id} class="flex items-center gap-2 px-2 py-1.5">
                <div class="flex-1 min-w-0">
                  <div class="text-sm text-gray-800 dark:text-gray-200 truncate">
                    {i.bezeichnung || i.ha_device_id}
                  </div>
                  <div class="text-gray-500 dark:text-gray-400">
                    {t(`exclusions.reason.${i.reason}`)} · {date(i.created_at)}
                  </div>
                </div>
                {i.reason === "trash" ? (
                  <span class="text-gray-400 text-right max-w-[45%]">{t("exclusions.trashHint")}</span>
                ) : (
                  <button
                    onClick={() => lift([i.ha_device_id])}
                    disabled={busy || !canEdit}
                    class="px-2 py-1 rounded-lg border border-gray-200 dark:border-gray-600 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-800 disabled:opacity-40"
                  >
                    {t("exclusions.lift")}
                  </button>
                )}
              </li>
            ))}
          </ul>
        )}
        {liftable.length > 1 && (
          <div class="mt-2 flex items-center gap-2">
            <button
              onClick={() => (confirmAll ? lift(null) : setConfirmAll(true))}
              disabled={busy || !canEdit}
              class={`px-3 py-1.5 rounded-lg text-white disabled:opacity-40 ${
                confirmAll ? "bg-amber-500 hover:bg-amber-600" : "bg-[#1F4E79] hover:bg-[#1a4268]"
              }`}
            >
              {confirmAll
                ? t("exclusions.liftAllConfirm", { count: liftable.length })
                : t("exclusions.liftAll", { count: liftable.length })}
            </button>
            {confirmAll && (
              <button onClick={() => setConfirmAll(false)} class="text-gray-400 hover:text-gray-600">
                {t("common.cancel")}
              </button>
            )}
          </div>
        )}
        {message && <p class="mt-2 text-gray-500">{message}</p>}
      </div>
    </details>
  );
}
