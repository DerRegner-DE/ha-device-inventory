import { render } from "preact";
import { initBasePath } from "./utils/navigate";
import { applyLicenseLanguage } from "./i18n"; // Initialize translations before rendering
import { hasFeature, initLicense } from "./license";
import { App } from "./app";
import "./styles/tailwind.css";

// Detect HA Ingress base path before anything else
initBasePath();

// Initialize license (async validation) then render
initLicense().finally(() => {
  // v3.1.0: Free ist Englisch -- schon beim Start, nicht erst beim Oeffnen der Einstellungen.
  // v3.2.0: Die gewaehlte Sprache bleibt dabei gemerkt und gilt wieder, sobald ein
  // Schluessel aktiviert ist (auch nach einem Schluesselwechsel).
  applyLicenseLanguage(hasFeature("multilingual"));
  window.addEventListener("licensechange", () => {
    applyLicenseLanguage(hasFeature("multilingual"));
  });
  const root = document.getElementById("app");
  if (root) {
    render(<App />, root);
  }
});
