import { useEffect, useRef, useState } from "preact/hooks";
import { t } from "../i18n";
import { useLanguage } from "../i18n";

interface BarcodeScannerProps {
  onScan: (data: string) => void;
  onClose: () => void;
}

type Scanner = import("html5-qrcode").Html5Qrcode;

/** Kamera anhalten, ohne je zu scheitern.
 *  v3.2.1 (Forum #93): html5-qrcode WIRFT in stop() sofort, wenn der Scanner
 *  nicht laeuft (keine Kamera, Zugriff abgelehnt, Freigabe noch offen) -- ein
 *  .catch() am Rueckgabewert greift dann nicht, und das Fenster ging nie zu. */
async function stopScanner(scanner: Scanner | null): Promise<void> {
  if (!scanner) return;
  try {
    await scanner.stop();
  } catch {
    // lief nicht -- nichts anzuhalten
  }
}

/** Grund, warum die Kamera nicht startet. html5-qrcode reicht den Fehler nur
 *  als Text weiter, der Name der DOMException steht darin. */
function cameraErrorKey(err: unknown): string {
  const text = String(err);
  if (/NotAllowedError|PermissionDenied|SecurityError/i.test(text)) return "scanner.errorDenied";
  if (/NotFoundError|DevicesNotFound|OverconstrainedError/i.test(text)) return "scanner.errorNoCamera";
  if (/NotReadableError|TrackStartError/i.test(text)) return "scanner.errorInUse";
  return "scanner.error";
}

export function BarcodeScanner({ onScan, onClose }: BarcodeScannerProps) {
  useLanguage();
  const scannerRef = useRef<HTMLDivElement>(null);
  const [error, setError] = useState<string | null>(null);
  const html5QrCodeRef = useRef<Scanner | null>(null);
  const onScanRef = useRef(onScan);
  const onCloseRef = useRef(onClose);
  onScanRef.current = onScan;
  onCloseRef.current = onClose;

  // Schliesst sofort; die Kamera haelt der Cleanup des Effekts unten an.
  const handleClose = () => onCloseRef.current();

  useEffect(() => {
    let mounted = true;

    (async () => {
      try {
        if (!window.isSecureContext) {
          if (mounted) setError(t("scanner.httpsRequired"));
          return;
        }

        const { Html5Qrcode } = await import("html5-qrcode");
        if (!mounted || !scannerRef.current) return;

        const scanner = new Html5Qrcode("barcode-reader");
        html5QrCodeRef.current = scanner;

        await scanner.start(
          { facingMode: "environment" },
          { fps: 10, qrbox: { width: 250, height: 250 } },
          (decodedText) => {
            if (html5QrCodeRef.current !== scanner) return; // schon verarbeitet
            html5QrCodeRef.current = null;
            stopScanner(scanner).then(() => {
              document.getElementById("barcode-reader")?.replaceChildren();
              if (mounted) onScanRef.current(decodedText);
            });
          },
          () => {}
        );
        // Waehrend der Freigabe-Frage geschlossen: Kamera nicht anlassen.
        if (!mounted) await stopScanner(scanner);
      } catch (err) {
        html5QrCodeRef.current = null;
        if (mounted) setError(t(cameraErrorKey(err)));
      }
    })();

    return () => {
      mounted = false;
      const scanner = html5QrCodeRef.current;
      html5QrCodeRef.current = null;
      void stopScanner(scanner);
    };
  }, []);

  if (error) {
    return (
      <div
        class="absolute top-0 left-0 w-full bg-black flex items-center justify-center"
        style="height: 100vh; height: 100dvh; z-index: 9999;"
      >
        <div class="text-white text-center p-4">
          <p class="mb-4">{error}</p>
          <button type="button" onClick={handleClose} class="px-4 py-2 bg-white text-black rounded-lg">
            {t("common.close")}
          </button>
        </div>
      </div>
    );
  }

  return (
    <div
      class="absolute top-0 left-0 w-full bg-black flex flex-col"
      style="height: 100vh; height: 100dvh; z-index: 9999;"
    >
      <div class="flex items-center justify-between p-4 flex-shrink-0">
        <h2 class="text-white font-semibold">{t("scanner.title")}</h2>
        <button type="button" onClick={handleClose} class="text-white p-2">
          <svg class="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>
      <div class="flex-1 flex items-center justify-center overflow-hidden">
        <div ref={scannerRef} id="barcode-reader" class="w-full max-w-md" />
      </div>
      <p class="text-center text-white/60 text-xs pb-8 flex-shrink-0">
        {t("scanner.hint")}
      </p>
    </div>
  );
}
