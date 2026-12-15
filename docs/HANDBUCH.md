# Geräteverwaltung — Benutzerhandbuch

Stand: v3.2.1 · 2026-12-15

Dieses Handbuch beschreibt Einrichtung und Bedienung der Geräteverwaltung und beantwortet die häufigsten Fragen aus dem Forum. Neu dabei? Dann am besten mit dem ersten Kapitel und dem Schnellstart beginnen. Wer eine ältere Version kennt, springt direkt zum Kapitel, das gerade Fragen aufwirft.

---

## Inhalt

1. [Wofür die Geräteverwaltung da ist](#wofür-die-geräteverwaltung-da-ist)
2. [Installation, Update, Deinstallation](#installation-update-deinstallation)
3. [Free und Pro](#free-und-pro)
4. [Schnellstart in 5 Schritten](#schnellstart-in-5-schritten)
5. [Geräte erfassen](#geräte-erfassen)
6. [Hausanlagen ohne Home Assistant dokumentieren](#hausanlagen-ohne-home-assistant-dokumentieren)
7. [Import aus Home Assistant](#import-aus-home-assistant)
8. [Home Assistant Integration (MQTT-Discovery)](#home-assistant-integration-mqtt-discovery)
9. [Multi-Channel-Geräte (Parent-Child)](#multi-channel-geräte-parent-child)
10. [Doppelte Geräte zusammenführen](#doppelte-geräte-zusammenführen)
11. [Versicherungs-Doku & Nachlass — die typischen Workflows](#versicherungs-doku--nachlass--die-typischen-workflows)
12. [Excel importieren](#excel-importieren)
13. [Filter, Suche und Sortierung](#filter-suche-und-sortierung)
14. [Pflegestand: geprüft, im Fokus, fehlende Angaben](#pflegestand-geprüft-im-fokus-fehlende-angaben)
15. [Papierkorb & Datenbank-Schnappschüsse](#papierkorb--datenbank-schnappschüsse)
16. [Häufige Fragen (FAQ)](#häufige-fragen-faq)
17. [Probleme beheben](#probleme-beheben)
18. [Datenschutz und Rechtliches](#datenschutz-und-rechtliches)
19. [Support und Kontakt](#support-und-kontakt)

---

## Wofür die Geräteverwaltung da ist

Ein Smart Home wächst: Router, Sensoren, Steckdosen, Kameras, Thermostate, Gateways. Wo steht die Seriennummer des Repeaters, wann wurde der Thermostat gekauft, läuft die Garantie noch, welcher Lichtschalter ist überbrückt? Die Geräteverwaltung ist eine durchsuchbare Inventarliste aller Geräte im Haus — direkt in Home Assistant.

Typische Einsätze:

- **Versicherung** — Inventar mit Seriennummern, Kaufdaten, Fotos und Belegen; im Schadensfall alles griffbereit.
- **Garantie** — Kaufdatum und Garantieende je Gerät.
- **Wartung** — Firmware, IP- und MAC-Adresse, Netzwerk und Integration auf einen Blick.
- **Übergabe, Rückbau, Nachlass** — die Liste für Angehörige, Elektriker oder Käufer: was läuft ohne Home Assistant, welche Schalter sind überbrückt, wo liegen die Unterlagen.
- **Vermietung und Steuer** — Ausstattung von Mietwohnungen oder betrieblich genutzte Geräte dokumentieren.

Die App läuft als Home-Assistant-Add-on mit eigener Datenbank, ist auf Handy, Tablet und PC nutzbar und funktioniert auch ohne Verbindung; Änderungen werden abgeglichen, sobald die Verbindung wieder steht.

![Startseite mit Übersicht nach Typ, Netzwerk, Strom und Garantie](screenshots/de_dashboard.png)

---

## Installation, Update, Deinstallation

**Voraussetzungen:** Home Assistant OS oder Supervised (der Menüpunkt *Apps*, früher *Add-ons*, muss vorhanden sein), Architektur amd64, aarch64 (z. B. Raspberry Pi 4/5) oder armv7, ein aktueller Browser. Kamera und Barcode-Scanner brauchen eine verschlüsselte Verbindung (HTTPS), siehe [Kamera und Scanner](#kamera-und-scanner).

**Installieren:**

1. In Home Assistant **Einstellungen → Apps** (in älteren Versionen **Add-ons**) → unten rechts **App installieren**. Es öffnet sich der **App-Store**.
2. Oben rechts das Drei-Punkte-Menü → **Repositories**.
3. `https://github.com/DerRegner-DE/ha-device-inventory` einfügen, **Hinzufügen**, Dialog schließen.
4. Im Store nach **Geraeteverwaltung** suchen (ggf. Seite neu laden) → **Installieren**.
5. **Starten**, **In Seitenleiste anzeigen** einschalten, **Benutzeroberfläche öffnen**.

**Aktualisieren:** Ein verfügbares Update zeigt Home Assistant unter *Einstellungen → Apps → Geräteverwaltung* (und bei den Benachrichtigungen) an. **Aktualisieren** klicken; *Vor dem Update ein Backup erstellen* eingeschaltet lassen ist empfehlenswert, weil Updates die Datenbank erweitern können. Alternativ *Automatische Updates* einschalten. Was neu ist, steht im Änderungsprotokoll (Changelog) des Add-ons. Nach einem Update lohnt ein Blick in den Abschnitt „Nach dem Update" des Schnellstarts.

**Deinstallieren:** *Einstellungen → Apps → Geräteverwaltung → Deinstallieren*. Dabei löscht Home Assistant das Datenverzeichnis des Add-ons mit Datenbank, Fotos und Lizenz. Vorher sichern: *Einstellungen → Daten exportieren* (JSON; Excel und PDF mit Pro) oder ein Home-Assistant-Backup, das das Add-on einschließt.

---

## Free und Pro

Die Grundfunktionen sind kostenlos; erweiterte Funktionen schaltet ein einmalig gekaufter Lizenzschlüssel frei (**9,99 €**, kein Abo).

| | Free | Pro |
|---|:---:|:---:|
| Geräte von Hand erfassen, alle Grundbereiche des Formulars | bis 50 | unbegrenzt |
| Sprachen | Englisch | Deutsch, Englisch, Spanisch, Französisch, Russisch |
| Dashboard, Suche, Filter, Sortierung, „Nur Hauptgeräte", Offline-Betrieb, Seitenleiste, Dunkelmodus | ✓ | ✓ |
| Pflegestand: „geprüft“ und „im Fokus“ markieren, danach filtern, Übersicht fehlender Angaben; Geräteliste nach Raum gruppiert (seit 3.2.0) | ✓ | ✓ |
| Eigene Kategorien, JSON-Export | ✓ | ✓ |
| Doppelte Geräte zusammenführen, Self-Imports aufräumen | ✓ | ✓ |
| Papierkorb, Datenbank-Schnappschüsse, Änderungshistorie | ✓ | ✓ |
| MQTT ausschalten, „Verwaiste Einträge aufräumen", „Alle MQTT-Einträge entfernen" | ✓ | ✓ |
| Vorhandene Fotos, Einbauort-Bilder, Dokumente und Übergabe-Angaben ansehen | ✓ | ✓ |
| HA-Import, Geräte neu kategorisieren | — | ✓ |
| Eigene Inventarnummer mit „Nächste freie Nummer“ und „Sachgesamtheit“ (ohne Pro: laufende Nummerierung, vorhandene Nummern bleiben sichtbar) | — | ✓ |
| PDF- und Excel-Export mit Vorlagen, Reihenfolge und Bildern im PDF; Excel importieren | — | ✓ |
| Kamera, QR-/Barcode-Scanner, Gerätefoto | — | ✓ |
| Dokumente hochladen, verlinken, löschen | — | ✓ |
| Einbauort-Bilder hinzufügen und löschen | — | ✓ |
| Übergabe-Felder bearbeiten („Funktioniert ohne Home Assistant?", „Wandschalter überbrückt?", „Externer Link") | — | ✓ |
| „Fest verbaut?“ bearbeiten und danach filtern; Vorbelegung beim HA-Import (seit 3.2.0) | — | ✓ |
| Sammelbearbeitung (*Auswählen*) | — | ✓ |
| MQTT einschalten, „MQTT-Verbindung testen", „Alle Geräte jetzt synchronisieren" (damit die Sensoren in HA und der *Besuchen*-Link) | — | ✓ |

Was schon erfasst ist, bleibt ohne Lizenz sichtbar, und MQTT lässt sich jederzeit ausschalten und aufräumen. So bleiben keine Reste zurück, wenn Pro einmal nicht mehr aktiv ist.

Ohne Lizenz sind Pro-Knöpfe ausgegraut, tragen den Zusatz „(Pro)" und reagieren weder auf Klick noch auf Überfahren. In den Einstellungen steht seit 3.1.1 darunter der Hinweis „Pro-Funktion – Lizenzschlüssel unter Einstellungen → Lizenz eintragen." mit dem Link **Pro kaufen – 9,99 €**.

**Kaufen:** in der App unter *Einstellungen → Lizenz* über **Pro kaufen** oder über den Link im README des GitHub-Repositorys. Bezahlt wird per Karte, Apple Pay oder Google Pay. Der Schlüssel wird direkt nach der Zahlung angezeigt und kommt zusätzlich per E-Mail. Ein Schlüssel gilt für bis zu drei Installationen und läuft nicht ab.

**Aktivieren:** *Einstellungen → Lizenz*, Schlüssel in das Feld *Lizenzschlüssel* eintragen, **Aktivieren**. Die Pro-Funktionen sind sofort frei. Seit 3.2.0 prüft das Add-on den Schlüssel selbst und braucht dafür kein Internet; früher gekaufte Schlüssel gelten unverändert weiter. Beim Eintragen meldet sich das Add-on einmal kurz bei unserem Lizenzdienst, damit die drei Installationen gezählt werden können — ist er nicht erreichbar, wird trotzdem freigeschaltet.

Kommt nach dem Kauf keine E-Mail an: Spam-Ordner prüfen, sonst an support@derregner.info schreiben.

---

## Schnellstart in 5 Schritten

1. **Add-on installieren** wie unter [Installation, Update, Deinstallation](#installation-update-deinstallation) beschrieben. Nach der Installation erscheint die Geräteverwaltung als Eintrag in der HA-Seitenleiste.
2. **Pro-Lizenz aktivieren** unter *Einstellungen → Lizenz*. Ohne Lizenz lassen sich bis zu 50 Geräte von Hand verwalten, die Oberfläche ist dann englisch. Pro sind unter anderem HA-Import, weitere Sprachen, PDF-/Excel-Export, MQTT, Kamera, Scanner, Dokumente, Einbauort-Bilder, Übergabe-Felder und Sammelbearbeitung — die vollständige Liste steht unter [Free und Pro](#free-und-pro).
3. **HA-Geräte importieren** (Pro) unter *Einstellungen → Home Assistant Import → HA-Geräte importieren*. Der Import kann bei großen Setups (300+) eine Minute dauern; er läuft im Hintergrund mit einer Fortschrittsanzeige. Übernommen werden Name, Hersteller, Modell, Firmware, Raum und Etage, Integration, Netzwerk und — seit 3.1.0 — Seriennummer, MAC-Adresse und Stromversorgung (Batterie/Akku), soweit Home Assistant sie kennt. Ein erneuter Import legt keine Geräte doppelt an und trägt bei vorhandenen Geräten Seriennummer und MAC nur in leere Felder nach. Solange noch kein Gerät erfasst ist, bieten Startseite und Geräteliste dafür den Knopf **Aus Home Assistant importieren** neben **Erstes Gerät hinzufügen** an; er führt direkt zu diesem Abschnitt (seit 3.1.1). Seit 3.2.0 zeigt der Knopf zuerst eine Vorschau der neuen Geräte, in der Sie auswählen; siehe [Import aus Home Assistant](#import-aus-home-assistant).
4. **Optional: MQTT-Discovery aktivieren** (Pro) unter *Einstellungen → Home Assistant Integration → Geräte in HA veröffentlichen* — ob das sinnvoll ist, steht im Kapitel [Home Assistant Integration](#home-assistant-integration-mqtt-discovery).
5. **Erste Geräte ergänzen**: Ein Gerät in der Liste antippen, dann *Bearbeiten*, und mindestens *Anschaffungsdatum* und *Garantie bis* eintragen, den Kaufpreis unter *Anmerkungen*. Mit Pro Foto und Einbauort-Bilder ergänzen und Belege als Dokumente hochladen — fertig für Versicherungs-Doku.

![Einstellungen mit Sprache, Home-Assistant-Import und Kategorien](screenshots/de_einstellungen.png)

### Nach dem Update auf 3.2.0

1. **Die App einmal in jedem Browser öffnen, in dem Sie bisher Geräte als geprüft abgehakt haben.** Das grüne Häkchen war bis 3.1.1 nur in diesem Browser gespeichert. Beim ersten Öffnen überträgt die App die vorhandenen Häkchen einmalig auf den Server; danach gelten sie auf jedem Gerät.
2. *Einstellungen → Geräte neu kategorisieren → Vorschau & gezielt zuordnen* (Pro) — trägt bei importierten Geräten „Fest verbaut“ nach (siehe Kapitel „Übergabe an jemand anderen“). Vorschau ansehen, Fehltreffer abwählen, übernehmen.
3. **Wer früher die Sammelbearbeitung genutzt hat** (*Auswählen → Typ ändern* oder *Integration ändern*): Bis 3.1.1 kamen diese Änderungen nicht auf dem Server an und standen nur im Browser — Export und andere Geräte zeigten weiter den alten Stand. *Einstellungen → Cache leeren* zeigt, was der Server hat; die Sammelbearbeitung dann bei Bedarf wiederholen.

### Nach dem Update auf 3.1.0

Einmal in dieser Reihenfolge:

1. *Einstellungen → Home Assistant Import → HA-Geräte importieren* (Pro) — ergänzt Seriennummer und MAC bei vorhandenen Geräten und löst falsche Router-Zuordnungen (siehe [Multi-Channel-Geräte](#multi-channel-geräte-parent-child)).
2. *Einstellungen → Mögliche Dubletten* — doppelte Geräte prüfen und zusammenführen (siehe [Doppelte Geräte](#doppelte-geräte-zusammenführen)).
3. *Einstellungen → Geräte neu kategorisieren → Vorschau & gezielt zuordnen* (Pro) — die Vorschau zeigt nach 3.1.0 deutlich mehr Vorschläge als früher, weil die Erkennung erstmals die Geräteklassen aus Home Assistant sieht. Außerdem wird die Stromversorgung nachgetragen. Erst die Vorschau ansehen, einzelne Zeilen abwählen, dann übernehmen. Alles ist über Schnappschuss und Geräte-Historie zurücknehmbar.

---

## Geräte erfassen

Neue Geräte über **Hinzufügen** in der unteren Leiste, vorhandene über die Detailseite → **Bearbeiten**. Pflicht sind nur *Gerätetyp* und *Bezeichnung*. Das Formular ist in Bereiche gegliedert, die sich auf- und zuklappen lassen:

| Bereich | Felder |
|---|---|
| Grunddaten | Gerätetyp, Bezeichnung, Inventarnummer mit Knopf „Nächste freie Nummer“ und Häkchen „Sachgesamtheit“, Modell, Hersteller, Firmware |
| Standort | Bereich aus Home Assistant (die Etage ergibt sich daraus) |
| Netzwerk & Strom | Netzwerk, Stromversorgung, IP-Adresse, MAC-Adresse |
| Details | Seriennummer, AIN/Artikelnummer, Anschaffungsdatum, Garantie bis |
| Home Assistant | Integration, Entity-ID, Device-ID |
| Notizen | Funktion, Anmerkungen, „Funktioniert ohne Home Assistant?“, „Wandschalter überbrückt?“, „Fest verbaut?“ (seit 3.2.0), Externer Link (die letzten vier bearbeiten: Pro) |

Beim Bearbeiten kommen darunter **Einbauort-Bilder** (Pro; mit Beschriftung, z. B. „hinter der Abdeckung oben links") und **Dokumente** (Pro; Rechnung, Anleitung — als Datei oder Link) hinzu. Ein Gerätefoto (Pro) lässt sich oben im Formular über das Kamera-Symbol aufnehmen oder als Datei auswählen. Ohne Pro bleiben vorhandene Bilder, Dokumente und Übergabe-Angaben sichtbar; das Formular zeigt dann den Hinweis „Übergabe-Felder bearbeiten ist eine Pro-Funktion. Vorhandene Angaben bleiben sichtbar." bzw. „Einbauort-Bilder hinzufügen oder löschen ist eine Pro-Funktion." Jede Änderung landet in der *Änderungshistorie* auf der Detailseite und lässt sich dort einzeln zurücknehmen.

**Integration** ist ein freies Feld: Die Vorschlagsliste enthält die gängigen Integrationen und alle, die im eigenen Bestand vorkommen; jeder andere Wert lässt sich eintippen.

**Auswahlwerte:**

- *Netzwerk:* WLAN, LAN, Zigbee, Z-Wave, Bluetooth, Thread/Matter, DECT, Powerline, HomeMatic RF, KNX, Modbus, 1-Wire, RS-232, EnOcean, USB
- *Stromversorgung:* Netzteil, 230V, Batterie, Akku, USB, PoE, Solar, Starkstrom
- *Gerätetypen (32):* Router, Repeater, Powerline, DECT Repeater, Steckdose, Lichtschalter, Leuchtmittel, Aktor/Relais, Schalter/Taster, Rollladen, Thermostat, Controller/Gateway, Kamera, Türklingel, Gong, Schloss, Alarmanlage, Sprachassistent, Smart TV, Streaming, Display/Dashboard, Tablet, Lautsprecher, Haushaltsgerät, Mähroboter, Bewässerung, Ventilator, Fernbedienung, Drucker, Sensor, Smartphone, Sonstiges

Eigene Gerätetypen legt man unter *Einstellungen → Kategorien verwalten* an; sie stehen danach in allen Auswahllisten, in der Sammelbearbeitung (Pro) und als Filter-Reiter.

![Formular „Neues Gerät“](screenshots/de_formular.png)

### Inventarnummer und Sachgesamtheit

*Neu in 3.2.0, Pro.* Ohne Pro bleibt es bei der laufenden Nummerierung; bereits eingetragene Nummern bleiben sichtbar, lassen sich aber nicht ändern. Wer seine Geräte schon mit eigenen Nummern beschriftet hat (Labeldrucker, Inventaraufkleber), trägt diese Nummer im Feld **Inventarnummer** in den Grunddaten ein. Neu bekleben muss niemand.

- Die Nummer ist frei wählbar und bleibt genau so stehen, wie sie eingetippt wurde: **führende Nullen bleiben erhalten** („0001“ bleibt „0001“), Buchstaben und Bindestriche sind erlaubt („A-01“).
- **Nächste freie Nummer** (*neu in 3.2.1*): Der Knopf neben dem Feld trägt die höchste vergebene Nummer plus eins ein und behält die Stellenzahl („0041“ → „0042“). Bei Nummern mit Text davor zählt er die Ziffern am Ende weiter („EDV-2024-00017“ → „EDV-2024-00018“). Verwenden Sie mehrere Nummernkreise, tippen Sie zuerst den Anfang ein (z. B. „EDV-“); bei leerem Feld gilt der Kreis mit den meisten Geräten. Lücken füllt die App nicht auf, und Nummern von Geräten im Papierkorb schlägt sie nicht erneut vor.
- Jede Nummer darf **nur einmal** vergeben sein. Ist sie schon belegt, speichert das Formular nicht und nennt das Gerät, das die Nummer bereits trägt. Groß-/Kleinschreibung und Leerzeichen am Rand zählen dabei nicht („a-01“ und „A-01“ sind dieselbe Nummer). Geräte im Papierkorb zählen nicht mit.
- **Ausnahme Sachgesamtheit:** Bilden mehrere Geräte zusammen ein Inventargut (z. B. PC mit Monitor und Tastatur), dürfen sie dieselbe Nummer tragen. Dazu bei **jedem** dieser Geräte das Häkchen **„Sachgesamtheit“** setzen. Fehlt der Haken bei einem davon, gilt die Nummer als doppelt.
- In der Geräteliste steht die Nummer vor dem Gerätenamen; die Liste lässt sich danach sortieren.
- Nummer und Häkchen lassen sich jederzeit ändern oder leeren. Jede Änderung steht in der Änderungshistorie und lässt sich dort zurücknehmen.
- Ist eine Nummer trotzdem doppelt vergeben (z. B. durch einen Excel-Import oder ein aus dem Papierkorb geholtes Gerät), zeigt die Detailseite einen gelben Hinweis mit den betroffenen Geräten.
- Die Inventarnummer wird beim Import aus Home Assistant nie überschrieben. Im Export (PDF/Excel) steht die Inventarnummer in allen vier Vorlagen und in der Standardliste direkt hinter der laufenden Nummer; die Spalte *Sachgesamtheit* gibt es zum Auswählen. Im PDF wird die Nummer nie gekürzt. Die Spalte steht immer da, auch wenn noch kein Gerät eine Inventarnummer trägt; in Excel können Sie die Nummern dort eintragen und wieder einlesen.

![Gerät bearbeiten mit Inventarnummer, Knopf „Nächste freie Nummer“ und Häkchen „Sachgesamtheit“](screenshots/de_formular_ausgefuellt.png)

### Kamera und Scanner

Mit Pro lassen sich Fotos direkt aufnehmen und QR-/Barcodes scannen. Eine MAC-Adresse im Code wird erkannt und eingetragen, sonst landet der Inhalt als Seriennummer im Formular; strukturierte Codes (z. B. `SN:…|MAC:…|MODEL:…`) füllen mehrere Felder auf einmal. Browser geben die Kamera nur über eine verschlüsselte Verbindung frei: über Home Assistant Cloud (Nabu Casa), ein eigenes Zertifikat oder einen Reverse Proxy. Bei Zugriff über `http://<IP>:8123` bleibt die Auswahl eines vorhandenen Bildes möglich, die Kamera nicht. Startet die Kamera beim Scannen nicht, nennt das Fenster seit 3.2.1 den Grund: keine Kamera gefunden, Zugriff im Browser nicht erlaubt oder Kamera anderweitig belegt.

---

## Hausanlagen ohne Home Assistant dokumentieren

Nicht alles, was im Haus dokumentiert gehört, hängt an Home Assistant: Photovoltaik und Wechselrichter, Batteriespeicher, Wärmepumpe, Wallbox, Poolheizung, Router und Netzwerk. Gerade diese Anlagen sind teuer, haben lange Garantien und Wartungsverträge — und wer das Haus übernimmt, muss wissen, wo die Unterlagen liegen. Die Geräteverwaltung führt sie als von Hand angelegte Geräte neben den importierten. Das geht auch ohne Pro (bis 50 Geräte) und ganz ohne Import.

1. **Kategorien anlegen** (einmalig): Unter *Einstellungen → Kategorien verwalten* eigene Kategorien wie „PV-Anlage“, „Batteriespeicher“, „Wärmepumpe“ oder „Wallbox“ hinzufügen. Sie stehen danach im Formular zur Auswahl und als Filter-Reiter über der Geräteliste.
2. **Gerät anlegen** über **Hinzufügen**: Gerätetyp und Bezeichnung sind Pflicht. Sinnvoll sind außerdem Hersteller, Modell, Seriennummer, Standort, *Anschaffungsdatum* und *Garantie bis*.
3. **Unter „Notizen“ festhalten, was ein Fremder wissen muss:** in *Funktion*, wofür die Anlage da ist; in *Anmerkungen* Installateur, Wartungsvertrag, Zählernummer und wo der Ordner mit den Unterlagen steht. Kennwörter gehören nicht hinein — ein Hinweis, wo sie liegen (Passwortmanager), genügt.
4. **Mit Pro:** *Funktioniert ohne Home Assistant?* auf *Ja, läuft auch ohne HA* stellen, wenn die Anlage autark läuft, *Fest verbaut?* auf *Ja, fest verbaut*, unter *Externer Link* das Herstellerportal oder die Anleitung eintragen, Rechnung, Inbetriebnahmeprotokoll und Datenblatt als Dokumente hochladen und ein Foto des Typenschilds aufnehmen.
5. **Ausgeben:** Die Vorlagen *Notfallmappe* und *Nachlass* im PDF-/Excel-Export (Pro) enthalten diese Geräte wie alle anderen.

Besteht eine Anlage aus mehreren Teilen (Wechselrichter, Speicher, Zähler), legen Sie jedes Teil einzeln an. Tragen die Teile im Inventar dieselbe Nummer, setzen Sie bei jedem das Häkchen **Sachgesamtheit** (siehe „Inventarnummer und Sachgesamtheit“).

Hängt eine Anlage später doch an Home Assistant, legt der Import sie als neues Gerät an. Auf der Detailseite führt **Mit anderem Gerät zusammenführen …** beide Einträge zusammen: Die Angaben des Zielgeräts bleiben, leere Felder werden aus dem anderen Eintrag ergänzt.

---

## Import aus Home Assistant

*Pro. Vorschau und Ausschlussliste neu in 3.2.0.* Unter *Einstellungen → Home Assistant Import → HA-Geräte importieren* übernimmt die Geräteverwaltung Geräte aus Home Assistant: Name, Hersteller, Modell, Firmware, Raum und Etage, Integration, Netzwerk, Seriennummer, MAC-Adresse und Stromversorgung, soweit Home Assistant sie kennt. Bei großen Anlagen läuft der Import im Hintergrund mit Fortschrittsanzeige.

### Vorschau: auswählen, was neu dazukommt

Der Knopf öffnet zuerst die Vorschau. Sie zeigt nur die Geräte, die der Import **neu** anlegen würde, nach Raum gruppiert; Geräte ohne Raum stehen unter „Ohne Raum“. Darüber steht, wie viele Geräte neu, schon vorhanden und ausgeschlossen sind.

1. Alle neuen Geräte sind angehakt. Was nicht ins Inventar soll, abwählen. Das Filterfeld hilft bei langen Listen; **Alle auswählen** bzw. **Auswahl aufheben** wirkt auf die gefilterte Liste.
2. **Nicht angehakte Geräte künftig ausschließen** ist voreingestellt: Abgewählte Geräte tauchen beim nächsten Import nicht wieder auf. Ohne diesen Haken werden sie nur diesmal übersprungen und beim nächsten Mal wieder angeboten.
3. **N importieren** startet den Import. Gibt es nichts Neues, heißt der Knopf **Nur vorhandene abgleichen**.

Vorhandene Geräte gleicht der Import in jedem Fall ab: Er trägt Seriennummer und MAC-Adresse in leere Felder nach und setzt die Zuordnung von Untergeräten neu (siehe [Multi-Channel-Geräte](#multi-channel-geräte-parent-child)). Von Hand eingetragene Werte in diesen Feldern bleiben stehen, die Inventarnummer wird nie überschrieben. Das Ergebnis steht unter dem Knopf, z. B. „5 neue Geräte importiert (7 HA-Geräte geprüft) (2 abgewählt und künftig ausgeschlossen)“.

![Import-Vorschau: neue Geräte nach Raum, abwählbar](screenshots/de_import_vorschau.png)

### Bewusst entfernte Geräte bleiben draußen

Bis 3.1.1 holte jeder weitere Import auch Geräte zurück, die man nach dem ersten Import gelöscht hatte. Seit 3.2.0 merkt sich die Geräteverwaltung solche Geräte:

- Ein Gerät, das Sie einzeln oder per Auswahl löschen, überspringt der Import, solange es im Papierkorb liegt. Stellen Sie es wieder her, ist es wieder ein normales Gerät.
- Löschen Sie es endgültig (von Hand oder automatisch nach 30 Tagen), bleibt es ausgeschlossen, bis Sie den Ausschluss aufheben.
- *Alle Geräte in Papierkorb*, der Excel-Import mit *Ersetzen*, das Zusammenführen von Dubletten und das Aufräumen alter Self-Imports schließen nichts aus; danach lässt sich wie gewohnt frisch importieren.
- Geräte, die beim Update auf 3.2.0 schon im Papierkorb liegen, gelten einmalig als ausgeschlossen.

### Liste „Vom Import ausgeschlossen“

Unter dem Import-Knopf steht die aufklappbare Liste **Vom Import ausgeschlossen (N)** mit Name, Grund (*im Papierkorb*, *endgültig gelöscht* oder *in der Vorschau abgewählt*) und Datum.

- **Aufheben** nimmt ein Gerät aus der Liste; die nächste Import-Vorschau bietet es wieder an. **Alle aufheben (N)** fragt einmal nach („Wirklich alle N aufheben?“).
- Geräte im Papierkorb lassen sich hier nicht aufheben; dort steht „Im Papierkorb wiederherstellen“. Sie werden im Papierkorb wiederhergestellt, sonst stünden sie nach dem nächsten Import doppelt da.
- Ohne Pro ist die Liste sichtbar, Aufheben geht nicht.

---

## Home Assistant Integration (MQTT-Discovery)

Die mit Abstand häufigste Forum-Frage. Wir erklären, **was** der Toggle macht, **wann** er sinnvoll ist und **wie** man ihn wieder sauber loswird.

Einschalten, *MQTT-Verbindung testen* und *Alle Geräte jetzt synchronisieren* sind Pro. Ausschalten und die beiden Aufräum-Knöpfe gehen immer, auch ohne Lizenz.

### Was passiert beim Aktivieren?

Wenn Sie *Geräte in HA veröffentlichen* einschalten, publiziert das Add-on **pro Inventar-Gerät bis zu 6 MQTT-Discovery-Einträge** auf dem in den Add-on-Optionen konfigurierten Broker (default: `core-mosquitto`):

| Entity-Typ | Inhalt | Beispiel |
|------------|--------|----------|
| Sensor `*_warranty` | ISO-Datum bis wann Garantie läuft | `2027-03-15` |
| Sensor `*_warranty_days` | verbleibende Tage als Zahl | `123` |
| Sensor `*_purchase` | Kaufdatum | `2024-09-12` |
| Sensor `*_type` | Gerätetyp | `Router` |
| Sensor `*_location` | Standort | `Büro OG` |
| Binary-Sensor `*_warranty_active` | `on` solange Garantie läuft | `on` / `off` |

Diese Entities tauchen in HA unter *Einstellungen → Geräte & Dienste → MQTT* auf, eine eigene Geräte-Karte pro Inventar-Eintrag.

**Seit 3.1.0** trägt der Sensor `*_type` zusätzlich die gepflegten Angaben als Attribute: Standort, Seriennummer, Stromversorgung, Funktion, Anmerkungen, „Funktioniert ohne HA" und „Wandschalter überbrückt" samt Hinweisen, externer Link sowie die Zahl der Fotos und Einbauort-Bilder (Attribute `fotos` und `einbauort_bilder`). Leere Werte fehlen. Die beiden Zähler stimmen auch nach *Alle Geräte jetzt synchronisieren*; wer ein Foto oder Einbauort-Bild hinzufügt oder löscht, sieht die neue Zahl gleich danach in HA. In Automationen erreichbar z. B. über `state_attr('sensor.landroid_s300_device_type', 'seriennummer')`.

**Zurück in die App:** Auf der HA-Geräteseite jedes so veröffentlichten Geräts steht der Link **Besuchen**. Er öffnet direkt dieses Gerät in der Geräteverwaltung. Für Geräte anderer Integrationen (z. B. die Original-Geräteseite eines Shelly) kann ein Add-on keinen Link setzen — dort geht es nur über die MQTT-Karte des Inventar-Eintrags.

### Zugangsdaten für den MQTT-Broker

**Wofür:** Zum Veröffentlichen muss sich die Geräteverwaltung am MQTT-Broker anmelden; das Mosquitto-Add-on lässt nur angemeldete Teilnehmer zu. Ohne MQTT funktioniert die App ansonsten voll — betroffen sind nur die Sensoren in HA und der *Besuchen*-Link.

Das Add-on fragt die Zugangsdaten zuerst beim Supervisor an. Stellt das Mosquitto-Add-on sie dort bereit, ist nichts einzutragen. Meldet der Test unter *Einstellungen → Home Assistant Integration → MQTT-Verbindung testen* dagegen **„Not authorized"** (Code 135), braucht das Add-on einen Benutzer. Am einfachsten ein eigener Home-Assistant-Benutzer — das Mosquitto-Add-on akzeptiert jeden HA-Benutzer:

1. In Home Assistant links unten **Einstellungen** → **Personen** → oben den Reiter **Benutzer** öffnen (sichtbar für Administratoren; in älteren HA-Versionen erst nach Einschalten von **Erweiterter Modus** im eigenen Profil).
2. Rechts unten **Benutzer hinzufügen**. **Anzeigename** und **Benutzername** z. B. `geraeteverwaltung`, **Passwort** festlegen.
3. **Nur lokal** einschalten, **Administrator** aus lassen. **Erstellen**.
4. **Einstellungen** → **Apps** (in älteren Versionen **Add-ons**) → **Geräteverwaltung** → Reiter **Konfiguration**.
5. Bei **mqtt_user** den Benutzernamen, bei **mqtt_password** das Passwort eintragen. **Speichern**, dann oben auf dem Reiter **Info** **Neu starten**.
6. In der Geräteverwaltung *MQTT-Verbindung testen* — jetzt sollte „OK" kommen.

Warum ein eigener Benutzer statt des eigenen Kontos: Er hat keine Administratorrechte, meldet sich nur im Heimnetz an, und in der Add-on-Konfiguration steht sein Passwort statt Ihres eigenen. Wird er nicht mehr gebraucht, lässt er sich löschen, ohne etwas anderes zu berühren.

### Wann ist das sinnvoll?

- **Garantie-Erinnerungen**: Eine HA-Automation auf den Sensor `*_warranty_days`, die benachrichtigt, sobald der Wert auf 30 oder darunter fällt. Der Binary-Sensor `*_warranty_active` springt erst am Ablauftag auf `off` und taugt deshalb nicht für eine Vorwarnung.
- **Dashboard-Karten**: "Alle Geräte unter Garantie", "Geräte deren Garantie demnächst abläuft", sortiert nach `*_warranty_days`.
- **Inventar-Statistiken** im HA-Dashboard, ohne die Geräteverwaltung selbst öffnen zu müssen.

**Nicht** sinnvoll, wenn Sie das Add-on rein als Doku-Werkzeug nutzen — dann legt es nur HA-Karten an, die niemand anschaut.

### Aufräumen, wenn man's nicht mehr will

Eine häufig gestellte Frage: *"Wie lösche ich die ganzen MQTT-Topics wieder, wenn ich das Add-on ausschalte?"*

Standardmäßig **bleiben** die retained MQTT-Topics auf dem Broker liegen, auch wenn Sie den Schalter ausschalten. Das ist eine MQTT-Discovery-Eigenheit (HA löscht keine retained Messages, die ein anderer Producer geschrieben hat). Drei Wege zum sauberen Aufräumen:

1. **(Empfohlen) Verwaiste Einträge aufräumen**: Im Bereich *Home Assistant Integration* der Einstellungen gibt es seit v2.6.0 den Button **„Verwaiste Einträge aufräumen"**. Der Button entfernt alle retained Topics für Inventar-Geräte, die Sie in der Geräteverwaltung schon gelöscht haben. Aktive Geräte bleiben unberührt. Sicher als Routine-Aktion.

2. **Alle MQTT-Einträge entfernen**: Daneben der Button **„Alle MQTT-Einträge entfernen"** (rot). Mit Bestätigung. Räumt **jede** vom Add-on publizierte Discovery-Message weg, auch für Geräte die noch im Inventar sind. Sinnvoller letzter Schritt vor dem dauerhaften Deaktivieren von MQTT-Discovery.

3. **Manuell mit MQTT Explorer**: Topic `geraeteverwaltung/#` und `homeassistant/+/geraeteverwaltung/+/config` — pro Topic Rechtsklick → „Delete topic". Einzige Methode für Bestandsinstallationen ohne v2.6.0.

### Geräte bleiben in HA, nachdem ich sie im Add-on gelöscht habe

Bis v2.5.2 gab es einen Bug, der das MQTT-Cleanup beim Löschen einzelner Geräte überspringt — die Discovery-Topics blieben dann zurück, auch wenn der Add-on selbst ein „Lösche dieses Gerät"-Signal hätte schicken sollen. Ab v2.5.3 funktioniert der Single-Device-Cleanup wieder zuverlässig. Bestand: ein einmaliger Klick auf *Verwaiste Einträge aufräumen* räumt die Reste auf.

---

## Multi-Channel-Geräte (Parent-Child)

Beispiele: Shelly 2PM (zwei Steckdosen-Kanäle in einem Gehäuse), Tuya-Hubs, USB-Hubs, Bosch SHC mit angeschlossenen Thermostaten. HA legt für solche Setups oft mehrere Geräte an (Hauptgerät + ein Untergerät pro Kanal/Sensor) und verknüpft sie über `via_device_id`.

### Was die Geräteverwaltung daraus macht

- Beim HA-Import wird das `via_device_id` ausgewertet und als `parent_uuid` im Inventar gespeichert.
- In der Detail-Ansicht eines Untergeräts steht oben der Kasten **„Teil von: …"** mit klickbarem Sprung zum Hauptgerät.
- In der Detail-Ansicht eines Hauptgeräts steht der Kasten **„Untergeräte (N)"** mit der Liste aller Kinder.
- Drückt man im Untergerät auf **Zurück**, landet man wieder beim Hauptgerät — nicht in der globalen Liste.

### Sub-Geräte ausblenden

Bei Multi-Channel-Setups bläht die Liste schnell auf — drei Zeilen für ein physisches Gerät. In der Liste links neben der Sortierung gibt es den Button **„Nur Hauptgeräte"**; er erscheint nur, wenn mindestens ein Gerät als Untergerät einem Hauptgerät zugeordnet ist. Aktiv: Untergeräte sind versteckt, das Button-Label zeigt die Anzahl der versteckten Children. Filter ist Session-persistent.

**Router sind kein Hauptgerät (seit 3.1.0):** FRITZ!Box und UPnP melden in Home Assistant *jedes* Gerät im Netz als an sich hängend. Früher machte der Import daraus „Teil von FRITZ!Box" — Klingel, Mähroboter und Handys verschwanden dann im Filter *Nur Hauptgeräte*. Solche Router-Zuordnungen übernimmt der Import nicht mehr, vorhandene löst er beim nächsten Lauf. Echte Zentralen wie Zigbee-Koordinator, Bosch Smart Home Controller oder HomematicIP Access Point bleiben Hauptgerät ihrer Geräte. Zeigt ein bereits geöffneter Browser danach noch die alte Zuordnung: *Einstellungen → Lokalen Cache leeren → Cache leeren*.

**Routing-Hubs werden nicht versteckt:** HA setzt `via_device_id` auch für Geräte, die über eine Bridge angebunden sind (Zigbee2MQTT-Bridge → Hue/IKEA/Aqara, ZHA-Coordinator → Endgeräte, Z-Wave-JS-Stick → Endgeräte, Matter-Server → Endgeräte). Diese „Children" sind eigene Hardware, nur die Bridge ist Software. Der Filter behandelt Geräte mit Integration `mqtt`, `zha`, `zwave_js` oder `matter` deshalb wie Hauptgeräte — sonst würde der Hauptgeräte-Filter die echten Lampen verstecken und nur die Bridge übrig lassen.

### Bearbeitung auf alle Kinder anwenden

Beim Bearbeiten eines Hauptgeräts mit Untergeräten erscheint am Ende der Form eine Checkbox **„Auch auf N Untergeräte anwenden"**. Aktiviert wird beim Speichern *zusätzlich* zu dem Hauptgerät ein Bulk-Update mit folgenden Feldern auf alle Children gespiegelt:

- Hersteller
- Anschaffungsdatum
- Garantie-bis
- Stromversorgung
- AIN-Artikelnummer

**Nicht** vererbt werden Felder, die kanal-spezifisch sind: Bezeichnung, Seriennummer, MAC, IP, Standort, Home-Assistant-IDs.

---

## Doppelte Geräte zusammenführen

*Neu in 3.1.0.* Seit HA 2026.8 legt Home Assistant für ein physisches Gerät oft mehrere Einträge an: den Shelly über seine eigene Integration und noch einmal über die FRITZ!Box; bei mehreren FRITZ!Boxen im Mesh sogar einmal pro Box. Im Inventar stand das Gerät dann mehrfach.

**Beim Import** fasst die App Einträge mit gleicher MAC- oder Zigbee-Adresse aus verschiedenen Integrationen bzw. Konfigurationen automatisch zu einem Gerät zusammen. Es bleibt der Eintrag der Integration, die das Gerät steuert (Shelly, Ring, Bosch …), nicht der des Routers. Der Zwilling wird gemerkt und beim nächsten Import nicht wieder angelegt.

**Bereits doppelt importierte Geräte** (aus Versionen vor 3.1.0):

1. *Einstellungen → Mögliche Dubletten* aufklappen, **Dubletten suchen**.
2. Die Liste zeigt Gruppen mit gleicher MAC-Adresse. Das oberste Gerät jeder Gruppe ist der Vorschlag, der bleibt.
3. Der Knopf **→ in „Name des Zielgeräts"** in einer Zeile führt dieses eine Gerät zusammen — oder **Alle Vorschläge übernehmen** (zweimal klicken zur Bestätigung) für alle Gruppen auf einmal.

**Von Hand**, für Geräte ohne gemeinsame Kennung: auf der Detailseite **Mit anderem Gerät zusammenführen …**, Zielgerät suchen und auswählen, **Zusammenführen**.

Was beim Zusammenführen passiert:

- Das Zielgerät behält alle seine Angaben. Leere Felder füllt die App aus dem anderen Gerät, Anmerkungen werden angehängt.
- Fotos, Einbauort-Bilder, Dokumente, Änderungshistorie und Untergeräte wandern zum Zielgerät.
- Das andere Gerät landet im Papierkorb. Vorher legt die App einen Datenbank-Schnappschuss an — über *Einstellungen → Datenbank-Schnappschüsse* lässt sich alles zurückholen.

---

## Versicherungs-Doku & Nachlass — die typischen Workflows

### Versicherung

Die Vorlage *Versicherung* im PDF-/Excel-Export wählt automatisch die Felder, die ein Versicherer typischerweise will:

- Nr, Inventarnummer (seit 3.2.0), Typ, Bezeichnung, Modell, Hersteller
- Seriennummer, AIN-Artikelnr
- Anschaffungsdatum, Garantie-bis, Standort, Anmerkungen
- Externer Link

Der PDF- und Excel-Export samt Vorlagen ist Pro.

Workflow:

1. Bei jedem wertigen Gerät: Foto aufnehmen, Kaufbeleg als Dokument hochladen (beides Pro), Anmerkungen mit Kaufpreis und ggf. Versicherungs-Notiz pflegen.
2. Einmal jährlich: *Einstellungen → Daten exportieren → PDF / Excel exportieren... → Vorlagen → Versicherung*, dann **PDF**. Das PDF enthält die Geräte als kompakte Tabelle; wer zusätzlich eine Detailseite pro Gerät will, wählt unter *Vorlagen* **Alle Felder** oder stellt die Felder von Hand zusammen (sehr lange Anmerkungen werden dort bei 1000 Zeichen gekürzt, mit Hinweis auf den Excel-Export).
3. Excel zusätzlich, wenn der Versicherer die Daten weiterverarbeitet — Excel führt die volle Anmerkungen-Länge in einer Zelle.

![Export-Dialog mit Vorlagen, Feldauswahl und Reihenfolge](screenshots/de_export.png)

### Nachlass

Die Vorlage *Nachlass* richtet sich an Angehörige — was ist es, wo steht es, gibt es noch Garantie, wo liegen die Unterlagen, läuft es ohne HA weiter:

- Nr, Inventarnummer (seit 3.2.0), Typ, Bezeichnung, Hersteller, Modell, Seriennummer, AIN-Artikelnr
- Anschaffungsdatum, Garantie-bis
- Standort, Etage
- Funktioniert ohne HA + Hinweis
- Externer Link
- Funktion, Anmerkungen

Netzwerkdetails (MAC, IP, Firmware, Integration) sind seit 3.0.0 bewusst nicht mehr dabei — sie interessieren Erben nicht und kosten nur Spaltenbreite.

---

### Übergabe an jemand anderen (Rückbau/Elektriker)

*Neu in 3.0.0.* Der Fall dahinter: Irgendwann steht jemand anderes vor der Anlage — Angehörige, ein Elektriker, ein Käufer. Diese Person kennt weder Home Assistant noch die Historie des Hauses.

Dafür gibt es vier Felder pro Gerät, ganz unten im Bearbeiten-Formular unter *Notizen*. Bearbeiten lassen sie sich mit Pro; vorhandene Angaben bleiben auch ohne Lizenz sichtbar.

**„Funktioniert ohne Home Assistant?"** — drei Möglichkeiten: *Unbekannt* (Voreinstellung, nichts wird ausgegeben), *Ja, läuft auch ohne HA*, *Nein, braucht HA*. Bei *Ja* oder *Nein* erscheint darunter ein Hinweisfeld für den Klartext: „Schalter direkt an der Wand", „Thermostat lässt sich am Gerät stellen", „ohne HA gar nicht bedienbar".

**„Wandschalter überbrückt?"** (*neu in 3.1.0*) — für den Rückbau der wichtigste Punkt: Wurde für dieses Gerät ein Lichtschalter überbrückt, geht die Lampe nach dem Ausbau sonst nicht mehr. Drei Möglichkeiten (*Unbekannt*, *Ja, Schalter überbrückt bzw. entkoppelt*, *Nein*) und ein Hinweisfeld: welcher Schalter, welche Dose — oder welche Einstellung, denn oft ist gar nichts geklemmt, sondern der Aktor umgestellt (z. B. Shelly im Modus „detached"). Erscheint auf der Detailseite unter der Überschrift „Wandschalter". Im selben Kasten stehen „Abhängigkeit von Home Assistant" (die Angabe aus „Funktioniert ohne Home Assistant?") und „Externer Link".

**„Fest verbaut?“** (*neu in 3.2.0*) — sitzt das Gerät fest in Wand, Dose oder Verteilung (Unterputz-Aktor, Wandschalter, Einbausteckdose, Rollladenaktor)? Dann bleibt es beim Auszug im Haus, und der Ausbau ist Elektrikerarbeit; ein Zwischenstecker oder eine Lampe zieht dagegen mit um. Drei Möglichkeiten: *Unbekannt*, *Ja, fest verbaut*, *Nein, steckbar bzw. lose*. Beim Import aus Home Assistant belegt die App das Feld vor: Geräte der Typen Steckdose, Lichtschalter, Aktor/Relais und Rollladen bekommen *Ja*, sofern sie nicht mit Batterie oder Akku laufen (ein Funktaster klebt nur an der Wand). Die App füllt nur leere Felder und trägt nie von sich aus *Nein* ein. Leer bleibt das Feld, wenn Name oder Modell auf einen Zwischenstecker hindeuten (etwa „Plug“, „Zwischenstecker“, FRITZ!DECT 200, Tapo P110) oder der Eintrag gar kein Gerät ist (Bridge, Dienst, Server). Die Vorbelegung bleibt ein Vorschlag — wo sie nicht stimmt, auf *Nein* stellen. Für schon vorhandene Geräte holt *Einstellungen → Geräte neu kategorisieren → Vorschau & gezielt zuordnen* die Vorbelegung nach. Auf der Detailseite steht die Angabe im Kasten mit den Übergabe-Angaben, in der Geräteliste lässt sich danach filtern (*Fest verbaut: alle*).

**„Externer Link"** — ein Verweis in ein anderes System: das Dokument in Paperless-ngx, die Handbuchseite des Herstellers, ein Eintrag im eigenen Wiki. Der Link steht auf der Detailseite und öffnet sich in einem neuen Fenster. Ein bloßer Name wie `paperless.local/x` reicht, `https://` wird automatisch ergänzt.

![Gerätedetails mit Übergabe-Angaben (Wandschalter, Abhängigkeit von Home Assistant)](screenshots/de_detail.png)

Die Export-Vorlage **„Rückbau/Elektriker"** (*PDF / Excel exportieren... → Vorlagen*, Pro) macht daraus das Blatt, das man in den Hausanschlussraum legt:

- Nr, Inventarnummer (seit 3.2.0), Typ, Bezeichnung, Hersteller, Modell
- Standort, Etage
- Fest verbaut (seit 3.2.0)
- Netzwerk, Stromversorgung
- Ohne HA nutzbar + Hinweis
- Wandschalter überbrückt + Hinweis
- Externer Link
- Funktion, Anmerkungen

Bewusst **ohne** Seriennummern, Kaufdaten und Garantie: Das ist die Liste, die offen im Flur liegen kann, während die Versicherungs- und Nachlass-Vorlagen die vollständigen Daten enthalten.

Die Spalte *Integration* ist seit 3.0.0 nicht mehr dabei — `fritz` oder `bosch_shc` sind Home-Assistant-Interna und sagen einem Handwerker nichts.

Die Vorlage **„Notfallmappe"** (*neu in 3.1.0*) ist die Mappe für den Zählerschrank — für den Elektriker, Nachbarn oder Makler, den Angehörige im Notfall holen: Gerät, Etage und Standort, Hersteller, Modell, Seriennummer, Stromversorgung, läuft-ohne-HA, überbrückte Schalter, Kaufdatum, Garantie, Link zur Anleitung, Funktion und Anmerkungen. Ohne Netzwerkdetails. Kennwörter gehören nicht hinein — die App speichert grundsätzlich keine; ein Hinweis im Anmerkungsfeld, wo die Zugangsdaten liegen (Passwortmanager, Ordner), genügt. Seit 3.2.0 steht auch „Fest verbaut“ darin.

**Alle Vorlagen im Vergleich:**

| Vorlage | Für wen | Enthält |
|---|---|---|
| Versicherung | Sachbearbeiter im Schadensfall | Gerät, Seriennummer, Kaufdatum, Garantie, Standort, Link zur Rechnung |
| Rückbau/Elektriker | Handwerker vor Ort | Gerät, Standort, Netz, Strom, läuft-ohne-HA, überbrückte Schalter, Link — keine Kaufdaten, fest verbaut (seit 3.2.0) |
| Nachlass | Angehörige | Gerät, Seriennummer, Kaufdatum, Garantie, Standort, läuft-ohne-HA, Link |
| Notfallmappe | Helfer, den Angehörige holen | Gerät, Standort, Seriennummer, Strom, läuft-ohne-HA, überbrückte Schalter, Kaufdatum, Garantie, Link, fest verbaut (seit 3.2.0) |

Alle vier Vorlagen enthalten seit 3.2.0 außerdem die eigene Inventarnummer, direkt hinter der laufenden Nummer.

Als PDF kommt bei diesen vier Vorlagen eine kompakte Tabelle im Querformat heraus, rund zehn Seiten bei 300 Geräten. Detailseiten je Gerät gibt es mit **Alle Felder** (ebenfalls unter *Vorlagen*) oder wenn Sie die Felder von Hand zusammenstellen. Die eigene Feldauswahl merkt sich die App seit 3.1.0 auf dem Server — sie gilt also auch auf dem Handy oder nach dem Löschen der Browserdaten.

**Reihenfolge** (*neu in 3.1.0*): Im Export-Dialog lässt sich zwischen *Nach Kategorie gruppiert* (bisheriges Verhalten) und **Etage › Standort › Name** wählen. Für den Zettel im Sicherungskasten ist die zweite Variante die richtige: Wer davorsteht, sucht nach Raum, nicht nach Gerätenamen. In Excel kommt sie als durchgehende Tabelle ohne Kategorie-Zwischenzeilen, die sich frei sortieren und filtern lässt. Seit 3.2.0 gibt es zusätzlich **Inventarnummer**: eine durchgehende Liste nach der eigenen Inventarnummer („0002“ vor „0010“), Geräte ohne Nummer am Ende.

**Bilder im PDF** (*neu in 3.1.0*): Unter *Bilder im PDF* lassen sich **Einbauort-Bilder** und **Gerätefotos und Bild-Dokumente** zuwählen. Die Bilder stehen als Bildanhang am Ende des PDFs; in der Liste zeigt die Spalte *Bilder* bei jedem Gerät den Verweis (B1, B2 …). Ein Bild, das bei mehreren Geräten hängt, erscheint nur einmal, mit allen zugehörigen Geräten. Excel enthält keine Bilder.

## Excel importieren

*Neu in 3.1.0, Pro.* Unter *Einstellungen → Daten exportieren*, unterhalb der Export-Knöpfe, liest **Excel importieren** eine Excel-Datei aus *PDF / Excel exportieren...* wieder ein.

- Die Spalten erkennt die App an ihrer Überschrift, nicht an ihrer Position. Jede Feldauswahl funktioniert, nach Kategorie gruppiert ebenso wie als durchgehende Tabelle. Die Spalte *Etage* wird nicht übernommen.
- Fotos, Einbauort-Bilder und Dokumente sind nicht Teil der Datei.
- Die Spalte *Inventarnummer* (seit 3.2.0) exportiert die App als Textspalte, damit Excel beim Bearbeiten aus „0001“ keine 1 macht. Wer eine eigene Liste einliest, formatiert diese Spalte vorher als *Text*. Doppelt vergebene Nummern verhindern den Import nicht; die App nennt sie aber im Ergebnis, damit man sie nacharbeiten kann.
- Ohne weitere Auswahl kommen die Geräte **zusätzlich** zum Bestand hinzu. Wer den eigenen Export so wieder einliest, hat danach jedes Gerät doppelt.
- Mit dem Häkchen **„Vorhandene Geräte ersetzen (alle in den Papierkorb, vorher Schnappschuss)"** wandern alle bisherigen Geräte in den Papierkorb, bevor die Datei eingelesen wird. Nach der Dateiauswahl muss das mit **„Wirklich alle Geräte ersetzen?"** bestätigt werden.

---

## Filter, Suche und Sortierung

- **Suche** oben durchsucht Bezeichnung, Inventarnummer, Modell, Hersteller, Standort, MAC, IP, Seriennummer, Integration, Funktion und Typ.
- **Kategorie-Chips** unter der Suche: eingebaute Kategorien nur, wenn mind. 1 Gerät darin ist; eigene Kategorien (aus *Kategorien verwalten*) seit 3.1.0 immer, ebenso frei eingetippte Typen. Klick wechselt zwischen *aktiv* und *aus*. Aktiver Filter bleibt sichtbar, auch wenn das letzte Gerät aus dieser Kategorie verschwindet — damit man ihn wieder entfernen kann.
- **Foto-Vorschau**: Hat ein Gerät ein Foto, zeigt die Liste es als kleine Vorschau (seit 3.1.0).
- **Donut-Charts** und **Top-10-Listen** im Dashboard sind klickbar — der Klick auf einen Hersteller-Balken setzt einen Hersteller-Filter und springt in die Geräteliste.
- **Filter-Chips** über der Liste (z.B. „Nach Hersteller (Top 10): BOSCH ×") zeigen den aktiven Filter, das X entfernt ihn.
- **Sortierung**: Dropdown rechts. Optionen: Zuletzt geändert (Default), Name A-Z/Z-A, Typ, Hersteller, Standort, Inventarnummer (seit 3.2.0; „0002“ vor „0010“, Geräte ohne Nummer am Ende), Garantie (am dichtesten Ablauf zuerst). Auswahl ist Session-persistent. Bei **Standort (gruppiert)** zeigt die Liste seit 3.2.0 Raum-Überschriften mit der Zahl der Geräte je Raum; Geräte ohne Raum stehen am Ende unter „Ohne Raum“.
- **„Nur Hauptgeräte"-Toggle**: blendet Children aus (siehe Kapitel Multi-Channel).
- **Sammelbearbeitung** (Pro): Mit **Auswählen** über der Liste mehrere Geräte markieren und gemeinsam *Typ ändern*, *Integration ändern* oder — seit 3.2.0 — **Markieren** wählen: als geprüft oder ungeprüft markieren, in den Fokus nehmen oder daraus entfernen, „Fest verbaut“ auf ja, nein oder unbekannt setzen. **Löschen** verschiebt die Auswahl in den Papierkorb. Ohne Pro ist der Knopf ausgegraut und trägt den Zusatz „(Pro)“. Behoben in 3.2.0: Typ- und Integrationswechsel per Sammelbearbeitung kommen jetzt auf dem Server an (siehe „Nach dem Update auf 3.2.0“). Im Auswahlmodus wählt ein Klick auf die Zeile das Gerät aus.
- **Pflegestand** (seit 3.2.0): Das Auswahlfeld *Pflegestand: alle* über der Liste zeigt nur *Ungeprüft*, *Geprüft* oder *Im Fokus* (siehe Kapitel „Pflegestand“).
- **Fest verbaut** (seit 3.2.0, Pro): Das Auswahlfeld *Fest verbaut: alle* daneben filtert nach ja, nein oder unbekannt.
- **Filter zurücksetzen** unter einer leeren Trefferliste hebt alle Filter auf einmal auf.

![Geräteliste, nach Inventarnummer sortiert](screenshots/de_geraete.png)

![Geräteliste nach Standort gruppiert, mit Geprüft-Häkchen und Fokus-Marker](screenshots/de_geraete_raum.png)

---

## Pflegestand: geprüft, im Fokus, fehlende Angaben

*Neu in 3.2.0.* Nach einem Import stehen schnell 200 bis 400 Geräte in der Liste. Der Pflegestand zeigt, wie weit Sie mit dem Durchsehen sind und was noch fehlt. Die Marker und Filter sind kostenlos; die drei Übergabe-Angaben zählen nur mit Pro mit, weil sie sich nur mit Pro eintragen lassen.

### Geprüft und „Im Fokus“

- **Geprüft:** Der Kreis unten links an jeder Gerätekarte hakt das Gerät ab (grünes Häkchen); ein zweiter Klick nimmt das Häkchen zurück. Auf der Detailseite steht derselbe Schalter als **Geprüft** bzw. **Ungeprüft** unter dem Namen. Geprüft heißt: Dieses Gerät ist durchgesehen, so wie es ist.
- **Im Fokus:** Der Schalter **Im Fokus behalten** daneben markiert Geräte, die Sie im Auge behalten wollen — Garantie läuft aus, Batterie schwächelt, Beleg fehlt noch. In der Liste trägt das Gerät dann ein gelbes Warndreieck hinter dem Namen.
- Beide Marker sind seit 3.2.0 **auf dem Server gespeichert** und damit auf jedem Gerät und in jedem Browser gleich. Bis 3.1.1 stand das Häkchen nur im jeweiligen Browser; vorhandene Häkchen übernimmt die App beim ersten Öffnen einmalig (siehe „Nach dem Update auf 3.2.0“).
- In der Änderungshistorie erscheinen die Marker nicht — sie sind Arbeitsnotizen, keine Gerätedaten.
- Für viele Geräte auf einmal: **Auswählen** → **Markieren** (Pro).

### Übersicht auf der Startseite

Der Abschnitt **Pflegestand** auf dem Dashboard zeigt:

- den Fortschritt („25 von 46 Geräten geprüft“) mit Balken,
- die Knöpfe **Ungeprüft: N** und **Im Fokus: N** — ein Klick öffnet die Geräteliste mit genau diesen Geräten,
- darunter die **fehlenden Angaben**: Raum, Hersteller, Modell, Seriennummer, Anschaffungsdatum und — mit Pro — „Funktioniert ohne HA?“, „Fest verbaut?“ und „Wandschalter überbrückt?“ (Letzteres nur bei Lichtschalter, Leuchtmittel, Aktor/Relais und Schalter/Taster). Ein Klick auf eine Zeile filtert die Liste auf die Geräte, denen diese Angabe fehlt; der Filter steht dann als Chip „Fehlt: …“ über der Liste.

Gezählt werden dabei nur **ungeprüfte** Geräte. Wer ein Gerät abhakt, obwohl die Seriennummer fehlt, hat entschieden, dass es so in Ordnung ist — es taucht in der Übersicht nicht mehr auf.

![Pflegestand auf der Startseite](screenshots/de_pflegestand.png)

### Hinweis auf der Detailseite

Solange ein Gerät nicht geprüft ist, steht auf seiner Detailseite ein gestrichelter Kasten **„Noch offen: …“** mit den fehlenden Angaben. Über **Bearbeiten** eintragen — oder das Gerät als geprüft markieren, dann verschwindet der Hinweis.

**Typischer Ablauf nach einem Import:** Liste auf *Ungeprüft* stellen, nach *Standort (gruppiert)* sortieren und Raum für Raum durchgehen: Angaben ergänzen, abhaken, Unklares in den Fokus nehmen.

---

## Papierkorb & Datenbank-Schnappschüsse

### Papierkorb

- Gelöschte Geräte kommen zuerst in den Papierkorb und lassen sich 30 Tage lang unter *Einstellungen → Papierkorb* wiederherstellen.
- Nach 30 Tagen löscht die App sie automatisch endgültig. Sie prüft das beim Start des Add-ons und danach einmal täglich. Vorher legt sie einen Schnappschuss an („Vor automatischem Leeren des Papierkorbs (30 Tage)"); darüber lässt sich auch das zurückholen.
- Zwei Wiederherstell-Modi: pro Eintrag (per-Zeile-Button) oder Bulk („N wiederherstellen" oben rechts nach Auswahl).
- *Endgültig löschen* entfernt das Gerät samt Fotos, Einbauort-Bildern und Dokumenten, auch die zugehörigen Dateien.
- **Papierkorb leeren** (oben im Papierkorb) löscht alle Einträge auf einmal endgültig. Der erste Klick fragt „Wirklich alle {N} endgültig löschen?", erst der zweite löscht. Vorher legt die App einen Schnappschuss an („Vor Leeren des Papierkorbs"); dasselbe gilt, wenn Sie mehrere ausgewählte Einträge endgültig löschen.
- Der Knopf *Alle Geräte in Papierkorb* (Einstellungen, ganz unten) ist als Letzter-Reset-Knopf gedacht — schiebt das gesamte Inventar in den Papierkorb mit Snapshot.

### Datenbank-Schnappschüsse

- Vor jeder Massenaktion legt die App automatisch einen Schnappschuss der Datenbank an: mehrere oder alle Geräte löschen, neu kategorisieren, Sammelbearbeitung, Zusammenführen, „Alle Vorschläge übernehmen", Kategorie löschen, Excel-Import mit Ersetzen, Self-Imports aufräumen, Papierkorb leeren oder mehrere Einträge endgültig löschen, automatisches Leeren des Papierkorbs und vor jedem Wiederherstellen.
- Von Hand: *Einstellungen → Datenbank-Schnappschüsse* → **Schnappschuss jetzt anlegen**, z. B. vor eigenen Aufräumarbeiten. Er erscheint in der Liste als „Von Hand angelegt".
- Liste unter *Einstellungen → Datenbank-Schnappschüsse*. Pro Eintrag: Anlass in Klartext (z. B. „Vor Zusammenführen", „Vor Löschen der Kategorie „…""), Alter und Größe.
- *Wiederherstellen* überschreibt die aktuelle DB mit dem Snapshot — ein „Undo für die letzte Aktion".

---

## Häufige Fragen (FAQ)

### „Mein Add-on zeigt 1500 Geräte, ich habe aber nur 200."

Vor v2.5.2 wurde der HA-Import mehrfach ausgeführt, während MQTT-Discovery aktiv war. Der Import hat damals die vom Add-on selbst publizierten Geräte zurückgezogen — Inventar-Anzahl verdoppelte sich pro Import. Fix:

1. Updaten auf mindestens v2.5.2.
2. *Einstellungen → Mögliche Dubletten* aufklappen, Abschnitt „Eigene MQTT-Geräte aus altem Import", **Self-Imports aufräumen**. Der Knopf verschiebt diese Einträge in den Papierkorb; vorher legt die App einen Schnappschuss an. Andere Geräte bleiben unberührt.
3. Nach 30 Tagen löscht die App sie automatisch endgültig. Wer's eilig hat: *Einstellungen → Papierkorb* → **Papierkorb leeren**.

### „Ich klicke ‚Dokument hochladen' und lande auf der Detailseite, ohne dass etwas hochgeladen wurde."

Bug bis v2.5.3. Ab v2.6.0 fixiert (`type="button"` an den Buttons, sonst submitten sie das umschließende Form). Update.

### „Beim Klick auf ‚In HA anzeigen' öffnet sich der Browser, und ich muss mich neu in HA einloggen."

Das betraf die HA Companion App auf dem Handy bis v2.5.3. Seit v2.6.3 erkennt das Add-on den Companion und öffnet das Gerät über den Deep-Link `homeassistant://navigate/…` direkt in der Companion App, ohne neue Anmeldung.

### „PDF-Export bricht das Layout bei einem Gerät mit langen Notizen."

Bug bis v2.5.3 (fpdf2 + Custom Header + multi_cell-Seitenwechsel). Ab v2.6.0 werden Notizen in der Detail-Sektion bei 1000 Zeichen gekappt mit dem Hinweis „... (N chars total — full text in Excel export)". Excel führt den vollen Text in einer Zelle ohne Layout-Probleme.

### „Wo ist der Lizenzschlüssel hinterlegt? Was passiert beim Add-on-Update?"

Lizenz wird im Add-on-Daten-Ordner als `license.json` gespeichert (von HA gemanaged). Add-on-Updates erhalten ihn. Reinstallation = neue Eingabe nötig.

### „Bei anderen Benutzern fehlt die Geräteverwaltung in der Seitenleiste.“

Home Assistant zeigt Add-ons in der Seitenleiste nur Benutzern mit Administratorrechten; das ist die Voreinstellung von Home Assistant für Add-ons (`panel_admin`), nicht eine Einstellung der Geräteverwaltung. Benutzer ohne Administratorrechte sehen den Eintrag nicht. Wer die Liste weitergeben will, ohne jemanden zum Administrator zu machen, nutzt den PDF-/Excel-Export (Pro) oder den JSON-Export.

### „Welche Sprachen?"

DE, EN, ES, FR, RU. Umstellung unter *Einstellungen → Sprache*. Free-Tier ist auf EN beschränkt und startet direkt auf Englisch — Pro schaltet alle Sprachen frei. Ihre gewählte Sprache bleibt dabei gemerkt: Sobald ein Schlüssel aktiviert ist, gilt sie wieder, auch nach einem Schlüsselwechsel. Beim ersten Aktivieren stellt sich die Oberfläche auf die Sprache Ihres Browsers, sofern sie angeboten wird.

---

## Probleme beheben

### Der Browser blockiert den Export („Unsicherer Download blockiert")

Das passiert, wenn Sie Home Assistant über eine unverschlüsselte Adresse aufrufen, also `http://<IP>:8123`. Browser lassen aus solchen Seiten keine Dateien mehr herunterladen, ohne nachzufragen. Mit der App hat das nichts zu tun — der Export wird erzeugt und korrekt ausgeliefert.

**So kommen Sie an die Datei:** Im Download-Bereich des Browsers auf **Behalten** klicken. Die Datei ist vollständig und unverändert.

**So verschwindet die Nachfrage dauerhaft:** Rufen Sie Home Assistant über eine verschlüsselte Verbindung auf — über Home Assistant Cloud (Nabu Casa), über ein eigenes Zertifikat per Duck DNS und Let's Encrypt, oder über einen vorgeschalteten Reverse Proxy. Danach tritt das Problem nicht mehr auf.

### Wo liegen meine Daten, und wie sichere ich sie?

Alles, was die App speichert, liegt im Datenverzeichnis des Add-ons:

| Was | Wo |
|---|---|
| Datenbank mit allen Geräten | `/data/db/geraeteverwaltung.db` |
| Fotos und Einbauort-Bilder | `/data/photos/` |
| Dokumente | `/data/documents/` |
| Datenbank-Schnappschüsse | `/data/db/snapshots/` |
| MQTT-Schalter | `/data/db/mqtt_settings.json` |
| Lizenzschlüssel | `/data/db/license.json` |

**Sichern** brauchen Sie nichts von Hand: Ein Home-Assistant-Backup nimmt das Add-on-Datenverzeichnis vollständig mit. Wer die Geräteliste zusätzlich außerhalb von HA halten will, nutzt *Einstellungen → Daten exportieren → JSON Export*. Vor eigenen Eingriffen hilft *Einstellungen → Datenbank-Schnappschüsse → Schnappschuss jetzt anlegen*; der Schnappschuss liegt allerdings ebenfalls im Add-on-Datenverzeichnis.

**Nicht** in die Datenbank hineinschreiben, während das Add-on läuft. Wer sie über Samba oder SSH öffnet und bearbeitet, riskiert eine beschädigte Datei — die App hält sie geöffnet. Zum Ansehen erst das Add-on stoppen.

### MQTT-Verbindung schlägt fehl

In *Einstellungen → Home Assistant Integration* gibt es **„MQTT-Verbindung testen"**. Der Button gibt eine konkrete Fehlermeldung zurück, mit Hinweis je nach Fehlercode:

- **Code 4 / 5 / 135 (Anmeldung abgelehnt, „Not authorized")**: Es fehlen Zugangsdaten oder sie stimmen nicht. Schritt für Schritt unter [Zugangsdaten für den MQTT-Broker](#zugangsdaten-für-den-mqtt-broker).
- **Verbindung verweigert**: Läuft der Mosquitto-Broker? Port korrekt (1883 unverschlüsselt, 8883 TLS)?
- **Nicht erreichbar / Timeout**: Hostname/IP korrekt? Bei externem Broker: HA-Netzwerk muss den Broker erreichen können.
- **DNS-Fehler**: `mqtt_host` Feld in den Add-on-Optionen prüfen.

### HA-Import gibt 502 Bad Gateway

Bug bis v2.5.2 — der Import lief länger als das HA-Ingress-HTTP-Timeout. Ab v2.5.3 läuft der Import im Hintergrund mit Progress-Polling, kein Timeout mehr.

### Diagnose-Bericht für GitHub-Issue

*Einstellungen → Support & Diagnose* baut einen Bericht mit Add-on-Version, Architektur, Python-Version, MQTT-Status (ohne Zugangsdaten), Geräte-Anzahl und letzten 200 Log-Zeilen. Passwörter, Tokens und E-Mail-Adressen werden automatisch entfernt, bei IP-Adressen werden die letzten zwei Oktette maskiert. Per Klick übertragen oder in die Zwischenablage kopieren.

---

## Datenschutz und Rechtliches

**Wo die Daten liegen:** Alle Gerätedaten, Fotos, Einbauort-Bilder und Dokumente bleiben in Ihrer Home-Assistant-Installation (Datenverzeichnis des Add-ons). Für den Offline-Betrieb speichert zusätzlich der Browser jedes Geräts, mit dem Sie die App öffnen, die Gerätedaten und das Gerätefoto. Einbauort-Bilder und Dokumente liegen nur auf dem Server, nicht im Browser. Die App enthält kein Tracking und keine Analyse-Werkzeuge.

**Was das Add-on nach außen schickt:** Seit 3.2.0 prüft das Add-on den Lizenzschlüssel selbst. Beim Aktivieren und Deaktivieren schickt es eine Prüfsumme des Schlüssels (nicht den Schlüssel selbst) und eine zufällige Installationskennung an unseren Lizenzdienst (`geraeteverwaltung-lizenz.pages.dev`, betrieben bei Cloudflare), damit die drei Installationen je Schlüssel gezählt werden können. Nur vor 3.2.0 bei Lemon Squeezy gekaufte Schlüssel, die das Add-on noch nicht kennt, fragt es weiterhin dort ab — längstens bis Lemon Squeezy den Betrieb am 31.03.2027 einstellt. Gerätedaten verlassen Ihre Installation nur, wenn Sie selbst exportieren, einen Diagnose-Bericht absenden oder Geräte per MQTT an Ihren eigenen Broker veröffentlichen.

**Gewährleistung:** Die Software wird ohne Gewähr bereitgestellt; maßgeblich sind die Lizenzbedingungen im GitHub-Repository.

---

## Support und Kontakt

- **Fehler melden oder Funktion wünschen:** [github.com/DerRegner-DE/ha-device-inventory](https://github.com/DerRegner-DE/ha-device-inventory) → *Issues*. Am schnellsten mit dem Diagnose-Bericht aus *Einstellungen → Support & Diagnose*.
- **Ohne GitHub-Konto:** E-Mail an support@derregner.info.
- **Austausch mit anderen Nutzern:** Forum der simon42-Community, Thread „Geräteverwaltung".

---

Stand v3.2.1 · 2026-12-15. Fragen, die hier nicht beantwortet sind, gern als Issue auf GitHub oder per E-Mail an support@derregner.info — das Handbuch wird mit jeder Version nachgezogen.
