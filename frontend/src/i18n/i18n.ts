type Translations = Record<string, string>;
const translations: Record<string, Translations> = {};
const STORAGE_LANG = 'gv_language';
// v3.2.0: Die ohne Lizenz erzwungene Sprache (Englisch) darf die Wahl des Nutzers
// nicht ueberschreiben. Die Wahl steht getrennt in STORAGE_PREF, STORAGE_FORCED
// merkt, dass gerade nur die erzwungene Sprache gilt.
const STORAGE_PREF = 'gv_language_pref';
const STORAGE_FORCED = 'gv_language_forced';
const FREE_LANGUAGE = 'en';
const LANGUAGE_CODES = ['de', 'en', 'es', 'fr', 'ru'];

let currentLang = localStorage.getItem(STORAGE_LANG) || 'de';

function applyLanguage(lang: string) {
  currentLang = lang;
  localStorage.setItem(STORAGE_LANG, lang);
  window.dispatchEvent(new CustomEvent('languagechange'));
}

/** Sprache auf Wunsch des Nutzers setzen (Auswahl in den Einstellungen). */
export function setLanguage(lang: string) {
  localStorage.setItem(STORAGE_PREF, lang);
  applyLanguage(lang);
}

/** Erste Sprache des Browsers, die die App anbietet -- sonst null. */
function browserLanguage(): string | null {
  const nav = typeof navigator !== 'undefined' ? navigator : undefined;
  const wanted = [...(nav?.languages ?? []), nav?.language ?? ''];
  for (const entry of wanted) {
    const code = String(entry).slice(0, 2).toLowerCase();
    if (LANGUAGE_CODES.includes(code)) return code;
  }
  return null;
}

/**
 * Sprache an den Lizenzstand anpassen. Beim Start und bei jeder Lizenzaenderung aufrufen.
 *
 * Ohne das Merkmal "multilingual" gilt Englisch; die bisherige Wahl bleibt gemerkt.
 * Kommt das Merkmal (wieder) dazu, gilt die gemerkte Wahl. Gab es noch keine
 * (Neuinstallation, erster Kauf), gilt die Sprache des Browsers, sofern die App sie anbietet.
 */
export function applyLicenseLanguage(multilingual: boolean) {
  if (!multilingual) {
    localStorage.setItem(STORAGE_FORCED, '1');
    if (currentLang !== FREE_LANGUAGE) applyLanguage(FREE_LANGUAGE);
    return;
  }
  if (localStorage.getItem(STORAGE_FORCED) === '1') {
    localStorage.removeItem(STORAGE_FORCED);
    const wanted = localStorage.getItem(STORAGE_PREF) || browserLanguage();
    if (wanted && LANGUAGE_CODES.includes(wanted) && wanted !== currentLang) applyLanguage(wanted);
  }
  // Mit Lizenz ist die aktuelle Sprache die Wahl des Nutzers -- auch die aus aelteren
  // Versionen, die noch keine getrennte Wahl gespeichert haben.
  localStorage.setItem(STORAGE_PREF, currentLang);
}

export function getLanguage(): string {
  return currentLang;
}

export function getAvailableLanguages() {
  return [
    { code: 'de', name: 'Deutsch', flag: '\u{1F1E9}\u{1F1EA}' },
    { code: 'en', name: 'English', flag: '\u{1F1EC}\u{1F1E7}' },
    { code: 'es', name: 'Espa\u00f1ol', flag: '\u{1F1EA}\u{1F1F8}' },
    { code: 'fr', name: 'Fran\u00e7ais', flag: '\u{1F1EB}\u{1F1F7}' },
    { code: 'ru', name: '\u0420\u0443\u0441\u0441\u043a\u0438\u0439', flag: '\u{1F1F7}\u{1F1FA}' },
  ];
}

export function registerTranslations(lang: string, t: Translations) {
  translations[lang] = { ...translations[lang], ...t };
}

/** Is there a real translation for this key in any loaded language?
 *
 * ``t()`` falls back to returning the key itself, which is truthy — so
 * ``t(key) || fallback`` never reaches the fallback. Callers that build keys
 * dynamically (change history field names, for example) need this check.
 */
export function hasTranslation(key: string): boolean {
  return Boolean(
    translations[currentLang]?.[key] ||
    translations['en']?.[key] ||
    translations['de']?.[key]
  );
}

export function t(key: string, params?: Record<string, string | number>): string {
  const value = translations[currentLang]?.[key] || translations['en']?.[key] || translations['de']?.[key] || key;
  if (!params) return value;
  // v3.1.0: alle Vorkommen ersetzen -- replace() mit String-Muster traf nur das erste.
  return Object.entries(params).reduce((s, [k, v]) => s.split(`{${k}}`).join(String(v)), value);
}
