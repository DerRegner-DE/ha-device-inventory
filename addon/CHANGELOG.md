# Changelog

## 3.2.1

### Neu: Naechste freie Inventarnummer

- Knopf *Naechste freie Nummer* neben dem Feld *Inventarnummer* (Pro): traegt die hoechste vergebene Nummer plus eins ein und behaelt die Stellenzahl (0041 → 0042, EDV-2024-00017 → EDV-2024-00018).
- Bei mehreren Nummernkreisen zuerst den Anfang eintippen, z. B. „EDV-"; bei leerem Feld gilt der Kreis mit den meisten Geraeten. Luecken werden nicht aufgefuellt, Nummern aus dem Papierkorb nicht erneut vergeben.

### Behoben: Barcode-Scanner liess sich nicht schliessen

- Startete die Kamera nicht, blieb das schwarze Fenster „Scanner konnte nicht gestartet werden" stehen: *Schliessen* tat nichts, erst ein Wechsel in ein anderes Home-Assistant-Menue half. Dasselbe galt fuer das Kreuz oben rechts, solange der Browser noch nach der Kamera-Freigabe fragte. Beides schliesst jetzt sofort.
- Wird das Fenster waehrend der Freigabe-Frage geschlossen und die Kamera danach erlaubt, bleibt sie nicht mehr im Hintergrund an.
- Das Fenster nennt jetzt den Grund: keine Kamera gefunden, Zugriff im Browser nicht erlaubt oder Kamera anderweitig belegt.

## 3.2.0

### Wichtig: Lizenz funktioniert kuenftig ohne Lemon Squeezy

Unser bisheriger Zahlungsanbieter Lemon Squeezy stellt den Betrieb zum 31.03.2027 ein. Damit Ihre Pro-Lizenz davon nicht abhaengt, prueft die Geraeteverwaltung Schluessel ab 3.2.0 selbst, ohne Internet:

- **Bereits gekaufte Schluessel gelten weiter.** Sie muessen nichts tun — nach dem Update ist Pro wie gewohnt freigeschaltet, auch nach dem 31.03.2027 und auch bei einer Neuinstallation.
- Neue Schluessel (beginnen mit `GV2-`) werden beim Kauf automatisch per Mail verschickt und auf der Bestaetigungsseite angezeigt.
- Ein Schluessel gilt weiterhin fuer bis zu drei Installationen. Beim Eintragen meldet sich die Geraeteverwaltung einmal kurz bei unserem Lizenzdienst; ist er nicht erreichbar, wird trotzdem freigeschaltet.
- Der Link *Pro kaufen* fuehrt jetzt auf eine feste eigene Adresse, die zum jeweiligen Zahlungsanbieter weiterleitet.
- Neuer Zahlungsanbieter ist Stripe. Bezahlt wird per Karte, Apple Pay oder Google Pay; PayPal steht nicht mehr zur Verfuegung. Der Preis bleibt bei 9,99 EUR einschliesslich Steuer.

### Behoben: Oberflaeche blieb nach dem Aktivieren englisch

Ohne Lizenz ist die Oberflaeche englisch. Bisher blieb sie das auch, nachdem ein Schluessel eingetragen war — die Sprache musste von Hand zurueckgestellt werden, auch nach jedem Schluesselwechsel.

- Die gewaehlte Sprache bleibt jetzt gemerkt und gilt wieder, sobald ein Schluessel aktiviert ist.
- Beim ersten Aktivieren stellt sich die Oberflaeche auf die Sprache des Browsers (Deutsch, Englisch, Spanisch, Franzoesisch oder Russisch); andere Browsersprachen bleiben bei Englisch.
- Die Sprachauswahl in den Einstellungen wechselt sofort mit, ohne Neuladen.

### Neu: Folge-Import aus Home Assistant laesst entfernte Geraete draussen (GitHub #28)

Ein weiterer Import holte bisher alles wieder herein, was man nach dem ersten Import bewusst geloescht hatte. Ab 3.2.0 merkt sich die Geraeteverwaltung solche Geraete:

- Ein Geraet, das Sie einzeln oder per Auswahl loeschen, wird beim naechsten Import uebersprungen, solange es im Papierkorb liegt. Stellen Sie es wieder her, gilt es wieder als normales Geraet.
- Loeschen Sie es endgueltig (von Hand oder automatisch nach 30 Tagen), bleibt es ausgeschlossen, bis Sie den Ausschluss in den Einstellungen aufheben.
- *Alle Geraete in den Papierkorb* und der Excel-Import mit *Ersetzen* schliessen nichts aus — danach koennen Sie wie gewohnt frisch importieren.
- Geraete, die beim Update auf 3.2.0 schon im Papierkorb liegen, werden einmalig als ausgeschlossen uebernommen.
- **Vorschau vor dem Import:** *HA-Geraete importieren* zeigt zuerst die Geraete, die neu dazukaemen, nach Raum gruppiert und alle angehakt. Was nicht ins Inventar soll, waehlen Sie ab. Mit dem voreingestellten Haken *Nicht angehakte Geraete kuenftig ausschliessen* tauchen sie beim naechsten Import nicht wieder auf. Vorhandene Geraete gleicht der Import wie bisher ab (Seriennummer und MAC in leere Felder, Zuordnung von Untergeraeten).
- **Liste „Vom Import ausgeschlossen":** unter dem Import-Knopf, mit Grund und Datum. *Aufheben* einzeln oder alle; die naechste Vorschau bietet die Geraete dann wieder an. Geraete im Papierkorb werden dort wiederhergestellt statt aufgehoben.

### Neu: Eigene Inventarnummer mit Ausnahme „Sachgesamtheit"

Wer seine Geraete schon mit eigenen Nummern beschriftet hat (Labeldrucker, Inventaraufkleber), traegt diese jetzt im neuen Feld **Inventarnummer** in den Grunddaten ein — neu bekleben ist nicht noetig.

- Die Nummer bleibt genau so stehen, wie sie eingetippt wurde: fuehrende Nullen bleiben erhalten („0001"), Buchstaben und Bindestriche sind erlaubt.
- Jede Nummer darf nur einmal vergeben sein. Ist sie belegt, speichert das Formular nicht und nennt das Geraet, das sie schon traegt. Gross-/Kleinschreibung und Leerzeichen am Rand zaehlen nicht; Geraete im Papierkorb zaehlen nicht mit.
- **Sachgesamtheit:** Bilden mehrere Geraete zusammen ein Inventargut (z. B. PC mit Monitor), duerfen sie dieselbe Nummer tragen, wenn bei allen das Haekchen „Sachgesamtheit" gesetzt ist.
- Alle vier Export-Vorlagen (*Versicherung*, *Rueckbau/Elektriker*, *Nachlass*, *Notfallmappe*) und die Standardliste enthalten die Inventarnummer jetzt gleich hinter der laufenden Nummer. Im PDF wird die Nummer nie gekuerzt. Die Spalte steht immer da, auch wenn noch kein Geraet eine Inventarnummer traegt; in Excel laesst sie sich ausfuellen und wieder einlesen. Wer eine Vorlage schon gewaehlt hatte, klickt sie im Export-Dialog einmal neu an.
- Nummer und Haekchen lassen sich jederzeit aendern oder leeren; jede Aenderung steht in der Aenderungshistorie.
- Mit Pro steht die Nummer in der Geraeteliste vor dem Namen. Die Suche findet die Nummer. Geraeteliste und PDF/Excel-Export lassen sich danach sortieren („0002" vor „0010", Geraete ohne Nummer am Ende; im Export als durchgehende Liste), und PDF/Excel-Export haben die Spalten *Inventarnummer* und *Sachgesamtheit*. In Excel ist die Spalte als Text formatiert, damit die Nullen beim Bearbeiten nicht verloren gehen; der Excel-Import uebernimmt sie und meldet doppelt vergebene Nummern.
- Ist eine Nummer trotzdem doppelt vergeben (Excel-Import, Wiederherstellen aus dem Papierkorb), zeigt die Detailseite einen Hinweis. Der Import aus Home Assistant ueberschreibt die Nummer nie.
- Pro-Funktion. Ohne Lizenz bleibt es bei der laufenden Nummerierung; bereits eingetragene Nummern bleiben sichtbar, lassen sich aber nicht aendern, und die Sortierung nach Inventarnummer steht nicht zur Verfuegung.

### Neu: Pflegestand — geprueft, im Fokus, fehlende Angaben

Nach einem Import stehen schnell 200 bis 400 Geraete in der Liste. Der Pflegestand zeigt, wie weit Sie mit dem Durchsehen sind:

- **Geprueft-Haekchen am Server.** Das gruene Haekchen an der Geraetekarte gab es schon, es stand aber nur im jeweiligen Browser. Ab 3.2.0 ist es auf dem Server gespeichert und gilt auf jedem Geraet. Vorhandene Haekchen uebernimmt die App beim ersten Oeffnen einmalig — dazu die App einmal in jedem Browser oeffnen, in dem Sie bisher abgehakt haben.
- **Im Fokus behalten.** Neuer Marker auf der Detailseite fuer Geraete, die Sie im Auge behalten wollen. In der Liste traegt das Geraet dann ein gelbes Warndreieck.
- **Filter** ueber der Geraeteliste: ungeprueft, geprueft, im Fokus.
- **Uebersicht auf der Startseite:** Fortschritt („25 von 46 Geraeten geprueft") und die fehlenden Angaben je Feld — Raum, Hersteller, Modell, Seriennummer, Anschaffungsdatum, mit Pro auch die Uebergabe-Angaben. Ein Klick auf eine Zeile zeigt die betroffenen Geraete. Gezaehlt werden nur ungepruefte Geraete.
- **Hinweis auf der Detailseite:** „Noch offen: …" nennt, was dem Geraet fehlt, solange es nicht abgehakt ist.
- **Sammelbearbeitung** (Pro): neuer Knopf *Markieren* setzt geprueft, Fokus und „Fest verbaut" fuer die Auswahl.

Marker, Filter und Uebersicht sind kostenlos.

### Neu: „Fest verbaut?" und Geraeteliste nach Raum

- Neues Uebergabe-Feld **„Fest verbaut?"** (ja / nein / unbekannt, Pro): Sitzt das Geraet fest in Wand, Dose oder Verteilung, bleibt es beim Auszug im Haus, und der Ausbau ist Elektrikerarbeit.
- Der Import aus Home Assistant belegt das Feld vor: Steckdose, Lichtschalter, Aktor/Relais und Rollladen bekommen „ja", sofern sie nicht mit Batterie oder Akku laufen. Nur leere Felder, nie „nein". Fuer vorhandene Geraete traegt *Geraete neu kategorisieren → Vorschau & gezielt zuordnen* die Vorbelegung nach. Leer bleibt das Feld, wenn Name oder Modell auf einen Zwischenstecker hindeuten (z. B. „Plug", „Zwischenstecker", FRITZ!DECT 200, Tapo P110) oder der Eintrag gar kein Geraet ist (Bridge, Dienst, Server). Die Vorbelegung bleibt ein Vorschlag — wo sie nicht stimmt, bitte auf „nein" stellen.
- Filter *Fest verbaut: ja / nein / unbekannt* ueber der Geraeteliste, Anzeige auf der Detailseite, Aenderungshistorie, Excel-Import.
- Die Export-Vorlagen *Rueckbau/Elektriker* und *Notfallmappe* enthalten die Spalte „Fest verbaut". Wer eine der Vorlagen schon gewaehlt hatte, klickt sie im Export-Dialog einmal neu an.
- **Geraeteliste nach Raum:** Die Sortierung *Standort (gruppiert)* zeigt Raum-Ueberschriften mit der Zahl der Geraete; Geraete ohne Raum stehen am Ende.

### Neu im Handbuch: Hausanlagen ohne Home Assistant

Neues Kapitel fuer alles, was im Haus dokumentiert gehoert, aber nicht an Home Assistant haengt: PV-Anlage, Batteriespeicher, Waermepumpe, Wallbox, Router. Schritt fuer Schritt mit eigenen Kategorien, von Hand angelegten Geraeten und den Uebergabe-Angaben — geht auch in der kostenlosen Version. Dazu in den Haeufigen Fragen: Die Geraeteverwaltung erscheint in der Seitenleiste nur bei Benutzern mit Administratorrechten (Voreinstellung von Home Assistant fuer Add-ons).

### Verbessert: Export

- Im PDF brechen Spaltenkoepfe aus zwei Woertern auf zwei Zeilen um („Schalter gebrueckt", „Ohne HA nutzbar", „Fest verbaut"), statt abgeschnitten zu werden.
- Der Export-Dialog hebt die gewaehlte Vorlage hervor.

### Behoben: Sammelbearbeitung kam nicht am Server an

Wer in der Geraeteliste ueber *Auswaehlen* den Typ oder die Integration mehrerer Geraete aenderte, sah die Aenderung in der Liste — der Server hat sie aber nie erhalten. PDF- und Excel-Export, andere Browser und die Angaben in Home Assistant zeigten weiter den alten Stand. Die Sammelbearbeitung speichert jetzt auf dem Server; lehnt der Server ab, bleibt die Liste unveraendert und zeigt eine Meldung.

Fuer aeltere Faelle: *Einstellungen → Cache leeren* zeigt, was der Server hat. Die Sammelbearbeitung dann bei Bedarf wiederholen.

### Verbessert: Auswahlmodus der Geraeteliste

- Im Auswahlmodus waehlt ein Klick auf die Zeile das Geraet aus. Bisher oeffnete er das Geraet, und die Auswahl war danach weg.
- Im Dark Mode sind *Auswaehlen*, *Alle auswaehlen* und *Abbrechen* jetzt lesbar; der Knopf *Auswaehlen* wirkte dort wie gesperrt.

### Behoben: Sortierung der Geraeteliste hinkte einen Schritt hinterher

Beim Umschalten der Sortierung zeigte die Geraeteliste oft noch die vorherige Reihenfolge; erst ein Neuladen half. Die Liste sortiert jetzt sofort richtig.

### Behoben: Geleerte Felder blieben auf dem Server stehen

Wer beim Bearbeiten eines Geraets ein Feld leerte (z. B. Seriennummer, Modell oder Anmerkungen), sah es danach leer — auf dem Server blieb aber der alte Wert. PDF- und Excel-Export und die Angaben in Home Assistant zeigten weiter den alten Inhalt, und nach *Cache leeren* tauchte er auch in der App wieder auf. Geleerte Felder werden jetzt wirklich geloescht, und die Aenderung steht in der Aenderungshistorie. Wurde ein Feld frueher schon so „geleert", steht der alte Wert noch auf dem Server: einmal *Einstellungen → Cache leeren*, dann erscheint er wieder und laesst sich jetzt richtig loeschen.

## 3.1.1

Kleines Update auf Hinweis aus GitHub #25: Der Import aus Home Assistant war fuer neue Nutzer schwer zu finden, und gesperrte Pro-Knoepfe wirkten klickbar.

### Verbessert: Import aus Home Assistant direkt auf der Startseite

Solange noch kein Geraet erfasst ist, zeigen Startseite und Geraeteliste neben *Erstes Geraet hinzufuegen* den Knopf **Aus Home Assistant importieren** mit einem kurzen Satz, was der Import uebernimmt. Der Knopf fuehrt direkt zum Abschnitt *Einstellungen → Home Assistant Import*. Bisher stand der Import nur in den Einstellungen; wer ihn nicht fand, hat Geraete von Hand abgetippt.

### Behoben: Gesperrte Pro-Knoepfe wirkten klickbar

Ohne Lizenz wechselten ausgegraute Knoepfe wie *HA-Geraete importieren* beim Ueberfahren die Farbe, ein Klick tat aber nichts. Gesperrte Knoepfe reagieren jetzt nicht mehr aufs Ueberfahren und zeigen den Sperr-Mauszeiger. In den Einstellungen steht unter jeder gesperrten Funktion (HA-Import, Geraete neu kategorisieren, MQTT-Verbindung testen, PDF-/Excel-Export) der Hinweis „Pro-Funktion – Lizenzschluessel unter Einstellungen → Lizenz eintragen." mit Link zum Kauf.

### Behoben: Raumnamen auf der Startseite

Die Liste *Nach Standort (Top 10)* auf der Startseite zeigte bei importierten Geraeten die interne Kennung aus Home Assistant (z. B. „buro" oder „control_room") statt des Raumnamens. Sie nutzte seit 2.1.0 eine feste Beispielliste statt der importierten Namen. Ebenso zeigt der Filter-Chip in der Geraeteliste nach einem Klick auf einen Raum jetzt „Standort: Buero" statt der Kennung.

## 3.1.0

Feature-Release mit den im Forum zugesagten Uebergabe-Funktionen, neuen Exportmoeglichkeiten, Hilfe gegen doppelte Geraete seit HA 2026.8 — und einer gruendlich ueberarbeiteten Auto-Kategorisierung. Dabei kam ein alter Fehler ans Licht: Die Kategorisierung nach `device_class` hat seit 2.4.0 auf echten Anlagen nie gegriffen (siehe unten).

**Nach dem Update bitte einmal in dieser Reihenfolge:**

1. *Einstellungen → Home Assistant Import → HA-Geraete importieren* (Pro) — ergaenzt Seriennummer und MAC-Adresse bei vorhandenen Geraeten und loest falsche Router-Zuordnungen (siehe unten). Bestehende Eintraege werden nicht ueberschrieben.
2. *Einstellungen → Moegliche Dubletten* — doppelte Geraete pruefen und zusammenfuehren.
3. *Einstellungen → Geraete neu kategorisieren → Vorschau & gezielt zuordnen* (Pro) — die Vorschau zeigt diesmal deutlich mehr Aenderungen als frueher, ausserdem wird die Stromversorgung (Batterie/Akku) nachgetragen. Erst ansehen, dann uebernehmen; alles ist ueber Schnappschuss und Geraete-Historie zuruecknehmbar.

### Geaendert: Diese Funktionen sind ab 3.1.0 nur noch mit Pro nutzbar

README und Lizenzseite fuehrten sie schon als Pro, die App hat sie aber nicht gesperrt. Ab diesem Update sind sie ohne gueltige Lizenz nicht mehr verfuegbar:

- PDF- und Excel-Export mit Vorlagen, Reihenfolge und Bildern im PDF
- Sammelbearbeitung (*Auswaehlen*)
- MQTT: *Geraete in HA veroeffentlichen* einschalten, *MQTT-Verbindung testen*, *Alle Geraete jetzt synchronisieren* (damit auch die Sensoren in HA und der *Besuchen*-Link)
- Einbauort-Bilder hinzufuegen und loeschen
- Uebergabe-Felder bearbeiten: „Funktioniert ohne Home Assistant?", „Wandschalter ueberbrueckt?", „Externer Link"

Schon vorher Pro waren HA-Import, *Geraete neu kategorisieren*, weitere Sprachen, mehr als 50 Geraete, Kamera, QR-/Barcode-Scanner, Geraetefoto sowie Dokumente hochladen, verlinken und loeschen.

Was bleibt: Alle vorhandenen Fotos, Einbauort-Bilder, Dokumente und Uebergabe-Angaben bleiben sichtbar. MQTT laesst sich weiterhin ausschalten, und *Verwaiste Eintraege aufraeumen* und *Alle MQTT-Eintraege entfernen* bleiben frei. So bleiben keine Reste zurueck, wenn Pro nicht mehr aktiv ist. Bestehende Pro-Schluessel gelten unveraendert und schalten alles frei.

Ohne Lizenz startet die App jetzt direkt auf Englisch. Bisher stellte sie erst beim ersten Oeffnen der Einstellungen um.

### Neu: Excel importieren

*Einstellungen → Daten exportieren*, unter den Export-Knoepfen (Pro): liest eine Excel-Datei aus *PDF / Excel exportieren...* wieder ein. Bisher gab es den Import nur als Server-Aufruf, obwohl die Lizenzseite ihn schon nannte. Die Spalten werden ueber ihre Ueberschrift erkannt, nicht ueber die Position; jede Feldauswahl funktioniert, gruppiert oder als durchgehende Tabelle. Die Etage wird nicht uebernommen, Fotos, Einbauort-Bilder und Dokumente sind nicht Teil der Datei. Ohne weitere Auswahl kommen die Geraete zum Bestand hinzu — wer den eigenen Export so einliest, hat danach jedes Geraet doppelt. Mit *Vorhandene Geraete ersetzen (alle in den Papierkorb, vorher Schnappschuss)* wandern zuerst alle Geraete in den Papierkorb; das muss mit *Wirklich alle Geraete ersetzen?* bestaetigt werden.

### Neu: Papierkorb wird nach 30 Tagen geleert

Geloeschte Geraete werden nach 30 Tagen im Papierkorb automatisch endgueltig geloescht, so wie es App und Handbuch schon lange ankuendigen. Die App prueft das beim Start und danach einmal taeglich und legt vorher einen Schnappschuss an („Vor automatischem Leeren des Papierkorbs (30 Tage)"). Neuer Knopf *Papierkorb leeren* oben im Papierkorb: loescht alle Eintraege endgueltig, nach einem zweiten Klick auf „Wirklich alle {N} endgueltig loeschen?". Wie beim Loeschen mehrerer ausgewaehlter Eintraege legt die App vorher einen Schnappschuss an („Vor Leeren des Papierkorbs").

### Neu: Self-Imports aufraeumen

*Einstellungen → Moegliche Dubletten*, Abschnitt „Eigene MQTT-Geraete aus altem Import", Knopf *Self-Imports aufraeumen*. Er verschiebt die Geraete, die der HA-Import vor v2.5.2 aus den eigenen MQTT-Veroeffentlichungen der App angelegt hat, in den Papierkorb; vorher wird ein Schnappschuss angelegt. Bisher ging das nur per Server-Aufruf.

### Neu: Schnappschuss von Hand

*Einstellungen → Datenbank-Schnappschuesse → Schnappschuss jetzt anlegen*, etwa vor eigenen Aufraeumarbeiten. Er steht in der Liste als „Von Hand angelegt". Alle automatischen Schnappschuesse tragen jetzt einen lesbaren Anlass (z. B. „Vor Zusammenfuehren", „Vor Loeschen der Kategorie „…"", „Vor Bereinigung der Self-Imports") statt der internen Kennung.

### Neu: „Wandschalter ueberbrueckt?" pro Geraet

Im Forum der meistgenannte Punkt fuer den Rueckbau: Wer die Anlage spaeter abbaut, muss wissen, welcher Lichtschalter ueberbrueckt wurde, sonst geht die Lampe danach nicht mehr. Neues Feld im Formularbereich *Notizen* (unter *Anmerkungen*) mit *Unbekannt / Ja / Nein* und einem Freitext fuer Schalter, Dose oder Einstellung — das deckt auch den Fall ab, dass gar nichts geklemmt, sondern der Aktor umgestellt ist (Shelly „detached"). Erscheint auf der Detailseite, in der Historie und im Export; in der Vorlage *Rueckbau/Elektriker* ist es fest enthalten.

### Neu: Export-Vorlage „Notfallmappe"

Die Liste fuer den Zaehlerschrank: Geraet, Etage und Standort, Hersteller, Modell, Seriennummer, Stromversorgung, „laeuft ohne HA", ueberbrueckte Schalter, Kaufdatum, Garantie, Link zur Anleitung, Funktion und Anmerkungen. Gedacht fuer den Elektriker oder Helfer, den Angehoerige holen. Bewusst ohne Netzwerkdetails — und ohne Kennwoerter, die die App grundsaetzlich nicht speichert.

### Neu: Export nach Etage › Standort › Name

Im Export-Dialog ist die Reihenfolge waehlbar. „Etage › Standort › Name" liefert in Excel eine durchgehende Tabelle ohne Kategorie-Zwischenzeilen, die sich frei sortieren und filtern laesst. Die Spalte *Etage* zeigt jetzt den Namen aus Home Assistant statt der internen Kennung.

### Neu: Bilder im PDF (GitHub #26)

Im Export-Dialog lassen sich Einbauort-Bilder sowie Geraetefotos und Bild-Dokumente zuwaehlen. Sie erscheinen als Bildanhang am Ende des PDFs, in der Liste steht bei jedem Geraet der Verweis (B1, B2 …). Mehrfach hochgeladene gleiche Bilder erscheinen nur einmal, mit allen Geraeten, zu denen sie gehoeren. Die Bilder werden verkleinert eingebettet, damit das PDF handlich bleibt. Im Excel-Export gibt es keine Bilder.

### Neu: Doppelte Geraete zusammenfuehren

Seit HA 2026.8 legt Home Assistant fuer ein Geraet oft mehrere Eintraege an — etwa den Shelly ueber seine eigene Integration und noch einmal ueber die FRITZ!Box, bei mehreren FRITZ!Boxen im Mesh sogar mehrfach.

- **Beim Import** werden Eintraege mit gleicher MAC- oder Zigbee-Adresse aus verschiedenen Integrationen bzw. Konfigurationen zu *einem* Geraet. Es bleibt der Eintrag der steuernden Integration; der Zwilling wird gemerkt und beim naechsten Import nicht wieder angelegt.
- **Bereits doppelt importierte Geraete** listet *Einstellungen → Moegliche Dubletten* (gleiche MAC-Adresse) mit einem Vorschlag, welches bleibt. Einzeln oder mit *Alle Vorschlaege uebernehmen*.
- **Von Hand**: *Mit anderem Geraet zusammenfuehren …* auf der Detailseite, fuer alles ohne gemeinsame Kennung.

Fotos, Einbauort-Bilder, Dokumente, Historie und Untergeraete wandern dabei mit, leere Felder werden ergaenzt, Anmerkungen angehaengt. Das aufgeloeste Geraet landet im Papierkorb; vorher wird ein Schnappschuss angelegt.

### Neu: Von der HA-Geraeteseite zurueck in die App (GitHub #27)

Geraete, die die App per MQTT an Home Assistant meldet, haben auf ihrer HA-Geraeteseite jetzt einen *Besuchen*-Link, der direkt das Geraet in der Geraeteverwaltung oeffnet. Fuer Geraete anderer Integrationen kann ein Add-on keinen Link auf deren Geraeteseite setzen.

### Neu: Seriennummer und MAC-Adresse beim Import (GitHub #25)

Beide Werte kennt Home Assistant oft schon — jetzt kommen sie beim Import mit. Ein erneuter Import traegt sie bei vorhandenen Geraeten nach, aber nur in leere Felder.

### Neu: Stromversorgung beim Import

Geraete mit Batterie-Sensor bekommen *Batterie*, wiederaufladbare (Ladezustand, Maehroboter, Saugroboter, Smartphones) *Akku*. Ohne Hinweis bleibt das Feld leer, statt zu raten. Bei vorhandenen Geraeten ueber *Geraete neu kategorisieren*, nur wenn das Feld leer ist.

### Neu: Foto in der Geraeteliste

Hat ein Geraet ein Foto, zeigt die Liste eine kleine Vorschau statt des Anfangsbuchstabens.

### Neu: Mehr Angaben in Home Assistant

Die per MQTT gemeldete Entity *Device type* traegt jetzt die gepflegten Angaben als Attribute: Standort, Seriennummer, Stromversorgung, Funktion, Anmerkungen, „ohne HA" und ueberbrueckter Schalter samt Hinweisen, externer Link sowie die Zahl der Fotos und Einbauort-Bilder. Leere Werte werden weggelassen.

### Geaendert: Formular

*Integration* ist ein freies Feld mit Vorschlagsliste — die bisherige Auswahl kannte nur 36 Integrationen und zeigte bei allen anderen (z. B. Bosch Smart Home, FRITZ!Box, UPnP) ein leeres Feld. *Firmware* steht jetzt bei den Grunddaten, *Integration* im Bereich Home Assistant.

### Geaendert: MQTT-Zugangsdaten — eigener HA-Benutzer fuer Mosquitto

**Wofuer:** Damit die Geraeteverwaltung ihre Geraete in Home Assistant veroeffentlichen kann (*Geraete in HA veroeffentlichen*, Garantie-Sensoren, *Besuchen*-Link), muss sie sich am MQTT-Broker anmelden. Das Mosquitto-Add-on laesst nur angemeldete Teilnehmer zu — ohne Zugangsdaten meldet *MQTT-Verbindung testen* „Not authorized". Ohne MQTT funktioniert die App ansonsten voll; betroffen ist nur das Veroeffentlichen.

Das Add-on fragt die Zugangsdaten jetzt zuerst beim Supervisor an. Stellt das Mosquitto-Add-on sie dort bereit, ist nichts einzutragen. Sonst braucht es einen Benutzer — am einfachsten ein eigener Home-Assistant-Benutzer, denn das Mosquitto-Add-on akzeptiert jeden HA-Benutzer:

1. Home Assistant: *Einstellungen → Personen*, Reiter *Benutzer* (in aelteren HA-Versionen erst nach Einschalten von *Erweiterter Modus* im eigenen Profil sichtbar).
2. *Benutzer hinzufuegen*: *Anzeigename* und *Benutzername* z. B. `geraeteverwaltung`, *Passwort* festlegen. *Nur lokal* einschalten, *Administrator* aus lassen. *Erstellen*.
3. *Einstellungen → Apps (frueher Add-ons) → Geraeteverwaltung → Konfiguration*: Benutzername bei *mqtt_user*, Passwort bei *mqtt_password*. *Speichern*, dann auf dem Reiter *Info* *Neu starten*.
4. In der Geraeteverwaltung *MQTT-Verbindung testen* — jetzt kommt „OK".

Warum ein eigener Benutzer statt des eigenen Kontos: Er hat keine Administratorrechte, meldet sich nur im Heimnetz an, und sein Passwort steht in der Add-on-Konfiguration statt Ihres eigenen. Wird er nicht mehr gebraucht, laesst er sich loeschen, ohne etwas anderes zu beruehren.

### Behoben: Auto-Kategorisierung

- **`device_class` kam nie an.** Home Assistant liefert sie in der Liste der Entities nicht mit. Damit lief die Erkennung ueber Rauchmelder, Steckdosen, Fernseher usw. seit 2.4.0 auf echten Anlagen ins Leere, ebenso die Stromversorgung. Die Werte kommen jetzt aus den Zustaenden.
- **Integrationen mit vielen Geraetearten** (ZHA, Zigbee2MQTT, Hue, IKEA, Shelly, Tuya, Bosch Smart Home u. a.) entscheiden nicht mehr pauschal. Vorher wurde zum Beispiel jedes ZHA- und Zigbee2MQTT-Geraet „Controller/Gateway" und jede IKEA-Fernbedienung „Leuchtmittel".
- Ein Zwischenstecker heisst oft nach dem, was an ihm haengt — „Fernseher" ist dann eine Steckdose, kein Fernseher. Messstecker, die nur Werte melden, bleiben Steckdosen.
- Batterie- und Messwerte ueberstimmen den eigentlichen Geraetetyp nicht mehr (Thermostat mit Batterie bleibt Thermostat), ebenso die Kindersicherung eines Heizkoerperthermostats.
- Neu erkannt: Taster und Fernbedienungen, Bluetooth-Adapter, Haushaltsgeraete und Rollladen ueber den Namen, Wasser- und Rauchmelder auch ohne Sensor-Entity.

### Behoben: Router als „uebergeordnetes Geraet"

FRITZ!Box und UPnP melden in Home Assistant jedes Geraet im Netz als an sich haengend. Der Import machte daraus „Teil von FRITZ!Box" — Klingeln, Maehroboter und Handys verschwanden damit im Filter *Nur Hauptgeraete*. Router zaehlen nicht mehr als uebergeordnetes Geraet; vorhandene Zuordnungen dieser Art loest der naechste Import. Echte Zentralen (Zigbee-Koordinator, Bosch Smart Home Controller, HomematicIP Access Point) bleiben uebergeordnet.

### Behoben: weitere Fehler

- **Eigene Kategorien** fehlten in der Sammelbearbeitung und teils als Filter-Reiter. Sie stehen jetzt ueberall, auch wenn noch kein Geraet zugeordnet ist; *Kategorien verwalten* ist alphabetisch sortiert.
- **Eigene Feldauswahl im Export** ging auf einem anderen Geraet oder nach dem Loeschen der Browserdaten verloren — sie wird jetzt in der App gespeichert.
- **Endgueltig loeschen** im Papierkorb scheiterte bei einzelnen Geraeten mit Einbauort-Bildern oder Dokumenten. Jetzt verschwindet das Geraet samt Fotos, Einbauort-Bildern und Dokumenten, und die zugehoerigen Dateien werden mit entfernt (vorher blieben sie liegen).
- **MQTT-Zaehler:** Die Attribute `fotos` und `einbauort_bilder` fehlten nach *Alle Geraete jetzt synchronisieren*. Ausserdem meldet die App ein Geraet jetzt gleich neu an Home Assistant, wenn ein Foto oder Einbauort-Bild hinzukommt oder geloescht wird.
- **Nach einem Update zeigte die App in der HA-Seitenleiste weiter die alte Oberflaeche**, bis der Browser-Cache ablief. Die Startseite wird jetzt nie mehr zwischengespeichert.
- **Versionsanzeige** unten in den Einstellungen stand seit 2.0.0 fest auf „v2.0.0". Sie zeigt jetzt die installierte Add-on-Version.
- **Home-Assistant-Version im Fehlerformular** blieb nach einem HA-Update bis zum Neustart des Add-ons auf dem alten Stand.
- **PDF:** Im Querformat fehlte ab Seite 2 der Tabellenkopf; Ueberschriften, Zusammenfassung und Seitenzahl folgen jetzt der Add-on-Option `language` (Deutsch bei `de`, sonst Englisch), nicht der Sprachauswahl in der App; die Spalten fuer Ja/Nein sind breiter.

## 3.0.1

Bugfix-Release mit drei Fehlerbehebungen. Die ersten beiden gehoeren zusammen: Erst mit beiden werden auch bereits importierte Zigbee2MQTT-Geraete korrigiert.

### Zigbee2MQTT-Geraete wurden als WLAN gefuehrt

Jedes ueber Zigbee2MQTT eingebundene Geraet landete beim Import mit dem Netzwerktyp „WLAN" in der Liste — betroffen war jede Installation mit Z2M. Die Erkennung suchte nur nach dem Wort „Zigbee" in Name, Modell und Hersteller; Z2M benennt seine Geraete aber nach dem Hersteller („BSEED", „Tuya"), sodass allein die Bridge selbst richtig erkannt wurde.

Die Erkennung stuetzt sich jetzt auf zwei strukturelle Merkmale statt auf Namen: den Identifier-Praefix, den Zigbee2MQTT vergibt (`zigbee2mqtt_0xa4c1...`), und das Gateway, an dem das Geraet haengt (`via_device_id`). Z-Wave ueber MQTT (Z-Wave JS UI) wird auf demselben Weg erkannt. Tasmota, ESPHome und andere echte WLAN-Geraete am MQTT-Broker bleiben unveraendert WLAN. Gemeldet als GitHub #24.

**Betrifft auch 2.6.7.**

### „Kategorien neu zuordnen" korrigiert jetzt auch das Netzwerkfeld

Bisher lief die Netzwerk-Bestimmung ausschliesslich beim Import. Ein Geraet, das einmal falsch eingestuft war, blieb es fuer immer — die Schaltflaeche in den Einstellungen fasste nur den Geraetetyp an. Damit war der Fehler oben auf Bestandsdaten nicht reparierbar.

Vorschau und Anwenden pruefen jetzt beide Felder. In der Vorschau erscheint eine Zeile auch dann, wenn sich nur das Netzwerk aendert, und die Aenderung steht mit „vorher → nachher" daneben. Alles laeuft weiter ueber denselben Schnappschuss und landet in der Geraete-Historie, ist also zuruecknehmbar.

**Wer Zigbee2MQTT nutzt:** nach dem Update einmal *Einstellungen → Kategorien neu zuordnen* ausfuehren, dann stimmen auch die bestehenden Geraete.

### Bearbeiten verlor lokal Felder

Beim Speichern eines Geraets wurde der lokale Datensatz im Browser vollstaendig ersetzt. Vier Felder waren dabei nicht enthalten und danach weg: die Zuordnung zum Hauptgeraet (`parent_uuid`), das „Fertig"-Haekchen, die laufende Nummer und die Foto-Zuordnung.

Sichtbar wurde das als Untergeraet, das ploetzlich als eigenstaendiges Geraet in der Liste stand, und als „Fertig"-Haekchen, das sich bei jedem Speichern zurueckstellte. Auf dem Server waren die Werte die ganze Zeit korrekt — zurueckgeschrieben wurden sie aber nicht, weil der Abgleich nur bei hoeherer Versionsnummer greift und beide Seiten gleich hoch zaehlten. Ohne „Cache leeren" blieb der Verlust bestehen. Jetzt wird der bestehende Datensatz beim Speichern nur um die Aenderungen ergaenzt.

**Wer schon betroffen ist:** nach dem Update einmal *Einstellungen → Cache leeren*, dann ist der lokale Stand wieder vollstaendig.

### Hinweis: Preview-Add-on nicht mehr im Store

Mit 3.0.0 war versehentlich ein zweites Add-on „Geraeteverwaltung (Preview)" im Store sichtbar. Es ist entfernt und bekommt keine Updates mehr. Wer es installiert hat: Daten bei Bedarf in die normale Geraeteverwaltung uebernehmen und die Preview deinstallieren.

## 3.0.0

Feature-Release rund um ein Thema: Was passiert mit der Anlage, wenn jemand anderes davorsteht? Ausgeloest von simon42-Thread 92060 („Updates einstellen? Ich mag nicht mehr!"), in dem gleich mehrere Nutzer denselben Rat gaben — jede Grundfunktion muss auch ohne Home Assistant laufen, und die Nachkommen brauchen eine Liste, die ein Elektriker lesen kann.


### Neu: „Funktioniert ohne Home Assistant?" pro Geraet

Zwei Felder im Bearbeiten-Formular unter *Anmerkungen*: ein Dreizustand (*Unbekannt* / *Ja, laeuft auch ohne HA* / *Nein, braucht HA*) und ein Freitext-Hinweis dazu („Schalter direkt an der Wand", „nur ueber App bedienbar"). Beide erscheinen auf der Detailseite als eigene Karte oberhalb der Notizen und sind im Export waehlbar.

Der Zustand wird sprachneutral als `yes`/`no` gespeichert und erst beim Anzeigen uebersetzt — ein leeres Feld bleibt „unbekannt" und wird im Export nicht ausgegeben. Aenderungen landen wie jedes andere Feld in der Geraete-Historie.

DB: `devices.ohne_ha`, `devices.ohne_ha_hinweis` (beide TEXT, idempotente Migration, kein Re-Import noetig).

### Neu: Externer Link pro Geraet

Optionales Feld `external_url` — ein Deep-Link in ein anderes System: das Dokument in Paperless-ngx, die Handbuchseite des Herstellers, ein Wiki-Eintrag. Auf der Detailseite als Link mit Hinweis „Oeffnet in einem neuen Fenster". Die Eingabe wird serverseitig auf ein absolutes Schema normalisiert (dieselbe Regel wie bei Dokument-Links seit v2.6.5) — ohne `https://` loest der Browser die Adresse relativ zum Ingress-Pfad auf und landet bei 401.

### Neu: Export-Preset „Rueckbau/Elektriker"

Neben *Versicherung* und *Nachlass* ein drittes Preset: Standort, Stockwerk, Netzwerk, Stromversorgung, „Ohne HA nutzbar" samt Hinweis, externer Link, Funktion und Anmerkungen. Bewusst **ohne** Seriennummern, Kaufdaten und Garantie — das ist die Liste, die offen im Hausanschlussraum liegen darf. Handbuch und README beschreiben den Workflow.

### Verbesserung: Add-on-Version im Bug-Report vorbefuellt

„Problem auf GitHub melden" oeffnet jetzt das Formular-Template (`bug.yml`) statt eines freien Issue-Bodys und traegt die Add-on-Version aus `/api/health` ein. Vorher war das ein Freitextfeld, das der Melder aus dem Add-on-Store abtippen musste — entsprechend oft stand dort die HA-Version oder gar nichts. Der Diagnose-Bericht bleibt bewusst aus der URL (dort hatte er HTTP 414 ausgeloest, GH #19) und kommt weiter ueber die Zwischenablage; der Hinweis, in welches Feld er gehoert, steht jetzt unter dem Button.

### Intern: MQTT-Node-Name konfigurierbar

Die Discovery-Topics benutzten fest den Knoten `geraeteverwaltung`. Sobald zwei Installationen auf derselben HA-Instanz laufen, schreiben beide in dieselben retained Topics — „Discovery aufraeumen" in der Preview haette die Geraete der Produktivinstallation mitgeloescht. Neue Add-on-Option `mqtt_node_id` (Default `geraeteverwaltung`), durchgereicht als `GV_MQTT_NODE_ID`. Bestandsinstallationen aendern sich nicht; der Self-Import-Filter aus v2.5.2 greift weiterhin, weil beide Namen mit `geraeteverwaltung` beginnen.

### Alle drei Export-Vorlagen nach Zweck geschnitten

Eine Vorlage soll nur enthalten, was die Person braucht, die das Blatt in der Hand haelt. Danach sind alle drei ueberarbeitet:

| Vorlage | Leser | Spalten | Neu dabei | Entfernt |
|---|---|---|---|---|
| Versicherung | Sachbearbeiter im Schadensfall | 12 | Externer Link (zeigt auf die Rechnung) | — |
| Rueckbau/Elektriker | Handwerker vor Ort | 14 | Externer Link | Integration |
| Nachlass | Angehoerige | 16 | Ohne HA nutzbar, Hinweis ohne HA, Externer Link | MAC-Adresse, IP-Adresse, Firmware, Integration, Netzwerk |

`Integration` ist ein Home-Assistant-Interna (`fritz`, `bosch_shc`) und sagt weder einem Elektriker noch einem Erben etwas. Netzwerkdetails gehoeren in eine Bestandsaufnahme, nicht in eine Nachlassunterlage.

### PDF-Export ueberarbeitet

Bei mehr als acht Spalten wird jetzt quer gesetzt. Vorher blieben auf A4 hochkant bei 15 Spalten rund 12 mm je Spalte: Kopfzeilen ueberlappten, Werte waren auf sechs Zeichen gekuerzt. Dazu:

- Die Kuerzung wird **gemessen** statt geschaetzt. Vorher war fest mit 2 mm je Zeichen gerechnet, bei 7 pt Helvetica sind es rund 1,4 mm — es wurde also abgeschnitten, obwohl die Spalte noch Platz hatte. In einem Bestand mit 314 Geraeten sinkt der Anteil gekuerzter Bezeichnungen dadurch von rund einem Drittel auf 3 %.
- Die **laufende Nummer wird nie gekuerzt**. Ab 100 stand dort vorher „10." — eine Liste, deren Nummern nicht stimmen, ist als Referenz wertlos. Die Spalte waechst stattdessen mit der Geraetezahl mit.
- Die **Beschriftung folgt der eingestellten Add-on-Sprache**. Das PDF war durchgehend englisch, waehrend die Excel-Datei deutsch ist — beide entstehen im selben Dialog aus denselben Daten. Der Titel lautet nicht mehr „Insurance Documentation", unabhaengig von der gewaehlten Vorlage.
- **Detailseiten je Geraet** gibt es nur noch bei freier Feldauswahl. Die Rueckbau-Liste hatte damit 61 Seiten; jetzt sind es 10. Wer sie ausdruecklich will, haengt `details=true` an.

### Behoben: Excel-Export hat Geraete doppelt ausgegeben

Die Gruppierung nach Integration verglich Kategorie und Geraet als Teilzeichenkette in beide Richtungen. Dadurch passte `fritz` auch auf die Kategorie `fritz (device_tracker)`, und jedes FRITZ!Box-Geraet landete in zwei Kategorien. Eine Installation mit 314 Geraeten exportierte 478 Zeilen. Jetzt wird exakt auf den Wert oder ein Komma-Token verglichen, und jedes Geraet landet in genau einer Kategorie.

Im selben Zug zwei Kategorien repariert, die **nie** getroffen haben: gesucht wurde nach `boschshc`, die Datenbank schreibt aber `bosch_shc` mit Unterstrich; bei Tuya wurde nur `localtuya` erkannt. Betroffene Geraete lagen still unter „Sonstige Geraete".

**Betrifft auch 2.6.7.**

### Behoben: Aenderungshistorie zeigte rohe Schluessel

Statt „Bezeichnung" stand dort `history.field.bezeichnung`. In keiner Sprachdatei existierte auch nur ein `history.field.*`-Eintrag, und der vorgesehene Rueckfall griff nie, weil die Uebersetzungsfunktion bei fehlendem Schluessel den Schluessel selbst zurueckgibt — also einen wahren Wert. Neu: eine echte Existenzpruefung, 25 Feldnamen je Sprache, und der Wert von „Ohne HA nutzbar" erscheint als Text statt als `yes`.

**Betrifft auch 2.6.7.**

### Behoben: Geraetezahl zaehlte beim Oeffnen hoch und wieder runter

Die Synchronisation schrieb jedes Geraet einzeln in die lokale Datenbank und loeschte die verschwundenen danach ebenfalls einzeln. Die Oberflaeche haengt an einer Live-Abfrage und hat jeden Schreibvorgang nachgezeichnet — fuer den Anwender sah es aus, als wuerde die App seinen Bestand erst vervielfachen und dann loeschen. Bei 530 Geraeten waren das ueber 500 Transaktionen. Jetzt wird gesammelt und in einer Transaktion geschrieben; die Zahl springt in einem Schritt auf den Endwert, und das Dashboard oeffnet spuerbar schneller.

**Betrifft auch 2.6.7.**

### Neu: Aufraeumer fuer verwaiste Spiegel-Eintraege

`POST /api/ha/cleanup-orphans`. Der bisherige `cleanup-self-imports` erkennt selbst veroeffentlichte Geraete daran, dass ihr HA-Geraet *heute noch* die Kennung `geraeteverwaltung_` traegt. Wer das Veroeffentlichen abschaltet oder die Discovery-Topics aufraeumt, verliert dieses Merkmal — der Aufraeumer meldet dann „nichts gefunden", waehrend die Karteileichen im Inventar stehen bleiben.

Der neue Aufraeumer erkennt sie an drei Bedingungen: Der Eintrag zeigt auf ein HA-Geraet, das es nicht mehr gibt; es existiert ein zweiter Eintrag gleichen Namens, dessen HA-Geraet noch lebt; und niemand hat den Eintrag angefasst — keine Historie mit Quelle `user`/`bulk`, keine handgepflegten Felder, keine Fotos.

Nur dann gilt er als gefahrlos entfernbar. Andernfalls wird er zur Bestaetigung ausgewiesen und ausschliesslich geloescht, wenn seine UUID ausdruecklich mitgegeben wird. Verwaiste Eintraege **ohne** Zwilling bleiben unangetastet: Ein ausgestecktes Geraet ist immer noch ein Geraet. Geloescht wird weich.

Netzwerk, IP-Adresse und MAC-Adresse zaehlen dabei nicht als Handarbeit — die leitet der HA-Import selbst ab. Ohne diese Unterscheidung waeren in einer Beispielinstallation 138 von 271 Eintraegen faelschlich als „bearbeitet" eingestuft worden.

### Kleinigkeiten

- Der Knopf im Bearbeiten-Formular heisst in allen Sprachen „Speichern/Aktualisieren". Vorher stand beim Neuanlegen „Speichern" und beim Bearbeiten „Aktualisieren" — die Unterscheidung bringt dem Nutzer nichts.
- Die Karte auf der Detailseite heisst „Abhaengigkeit von Home Assistant" statt „Ohne Home Assistant", die Werte kurz „Laeuft auch ohne HA" und „Braucht HA". Vorher sagten Titel und Wert zweimal dasselbe.
- Das Feld „Externer Link" nimmt wieder Eingaben ohne Schema an. Es war als `type="url"` ausgezeichnet, wodurch der Browser `heise.de` abwies, bevor die serverseitige Normalisierung ueberhaupt zum Zug kam. Betraf auch das Dokument-Link-Feld.
- Beide Exporte heissen einheitlich `Device_Inventory_<Zeitstempel>`. Vorher hiess die PDF-Datei englisch und die Excel-Datei deutsch.
- Das Bug-Formular fuellt zusaetzlich die **Home-Assistant-Version** vor; `/api/health` liefert sie dafuer mit.
- Neben „Problem auf GitHub melden" steht jetzt eine Support-Adresse. Ein GitHub-Konto haben die wenigsten Home-Assistant-Nutzer; ohne sichtbare Alternative landen Rueckfragen im Forum oder nirgends.
- Im Export-Dialog erscheint bei unverschluesselter Verbindung ein Hinweis, dass der Browser den Download blockiert und man einmal auf „Behalten" klicken muss. Das ist eine Browser-Regel fuer `http://`-Seiten und laesst sich in der App nicht abstellen — auch nicht ueber einen Blob-Download, was geprueft wurde.
- Der Download laeuft trotzdem ueber `fetch` statt ueber einen Seitenwechsel: Dadurch stimmt der Dateiname aus dem `Content-Disposition`-Header, die Knoepfe sperren waehrend des Exports, und ein echter Fehlschlag wird sichtbar statt still.

### Migration

Keine Handarbeit. Die drei neuen Spalten werden beim Start ergaenzt, bestehende Zeilen bleiben unveraendert, kein Re-Import noetig. 15 neue Regressionstests (`backend/tests/test_v3_handover_fields.py`) decken Migration, Normalisierung, Historie und die Preset-Zusammensetzung ab.

## 2.6.7

Bugfix-Release.

### Bugfix: „Problem auf GitHub melden" scheiterte bei Zugriff über HTTP

Der mit v2.6.6 ergänzte Fallback-Anker behob das Problem für einen Teil der Nutzer nicht: Wer Home Assistant über eine unverschlüsselte Verbindung aufruft (z. B. `http://<LAN-IP>:8123`), bekam beim Klick auf „Problem auf GitHub melden" nur die Meldung „Konnte den Bericht nicht automatisch kopieren" — die GitHub-Seite öffnete sich nicht, und auch der Fallback-Link erschien nicht.

Ursache: `handleGithub` kopierte den Bericht zuerst per `navigator.clipboard.writeText` in die Zwischenablage und brach bei einem Fehler mit `return` ab — *bevor* `window.open` und der Fallback-Anker erreicht wurden. Die Clipboard-API steht aber nur in einem *Secure Context* zur Verfügung (HTTPS oder localhost); auf `http://<LAN-IP>:8123` ist `navigator.clipboard` schlicht nicht vorhanden und der Aufruf wirft. Damit war der gesamte Workflow für HTTP-Zugriffe blockiert — der Hinweis verwies zudem auf den Button „In Zwischenablage kopieren", der über dieselbe API ebenfalls fehlschlägt.

Fix (`frontend/src/components/DiagnosticPanel.tsx`):
- Die Issue-Seite wird jetzt **synchron zu Beginn** des Klicks geöffnet (`window.open`), noch vor jedem `await` — so ist die transiente User-Aktivierung frisch und der Popup-Blocker greift seltener. Der Fallback-Anker „Issue-Seite manuell öffnen" wird **immer** eingeblendet, unabhängig vom Ergebnis.
- Das Kopieren ist vom Öffnen **entkoppelt** und nur noch best-effort. Neue Helfer-Funktion `copyText` versucht `navigator.clipboard` nur im Secure Context und fällt sonst auf das Legacy-Verfahren (`document.execCommand("copy")` über ein temporäres Textfeld) zurück, das auch über HTTP funktioniert.
- Schlägt das Kopieren ganz fehl, wird statt einer Alert-Sackgasse der Diagnose-Bericht in der Vorschau eingeblendet, damit der Nutzer ihn manuell markieren und kopieren kann. Neuer i18n-Key `settings.diagnosticCopyManual` in allen fünf Sprachen.

## 2.6.6

Bugfix-Release.

### Bugfix: „Problem auf GitHub melden" öffnete GitHub nicht (Popup-Blocker / Companion-App)

Der mit v2.6.5 umgebaute GitHub-Issue-Workflow (Bericht in Zwischenablage, leeres Issue-Template öffnen) scheiterte bei einigen Nutzern am letzten Schritt: Die GitHub-Seite öffnete sich nicht, obwohl der Hinweis erschien und der Bericht in der Zwischenablage lag.

Zwei Ursachen: (1) `window.open` wurde erst nach zwei `await`-Aufrufen (Bericht generieren, Zwischenablage beschreiben) ausgeführt — die transiente User-Aktivierung des Klicks ist zu dem Zeitpunkt in manchen Browsern verbraucht, der Popup-Blocker verwirft das Fenster ohne Rückmeldung. (2) In der WebView der HA-Companion-App ist `window.open` generell wirkungslos. Zusätzlich lieferte der Feature-String `"noopener"` per Spezifikation immer `null` zurück, sodass eine Blockierung nicht erkennbar war.

Fix: `window.open` wird weiterhin versucht (jetzt ohne Feature-String, `opener` wird manuell gekappt). Unabhängig vom Ergebnis erscheint unter dem Button ein sichtbarer Link „Issue-Seite manuell öffnen" — ein echter Anker-Tap ist eine frische User-Geste, die Popup-Blocker durchlassen und die die Companion-App an den System-Browser weiterreicht. Code: `frontend/src/components/DiagnosticPanel.tsx`. Neue i18n-Keys `settings.diagnosticGithubOpenFallback` und `settings.diagnosticGithubOpenLink` in allen fünf Sprachen ergänzt.

## 2.6.5

Bugfix-Release. Vier unabhängige Fixes: Geräte-Editor, GitHub-Issue-Workflow, Papierkorb und Link-Eingabe.

### Bugfix: „Sonstiges"-Eingabefeld verlor nach dem ersten Zeichen den Focus

Beim Anlegen oder Bearbeiten eines Geräts mit eigenem Typ (Dropdown auf „Sonstiges" → Texteingabe darunter) klappte das Eingabefeld nach jedem Tastendruck wieder zu. Es wurde nur der erste Buchstabe übernommen, der Cursor verschwand, Weitertippen ging nur durch erneutes Klicken ins Feld — und das nach jedem Zeichen.

Ursache: Das Texteingabefeld war an die Bedingung `form.typ === "Sonstiges"` gekoppelt. Sobald der erste Buchstabe getippt wurde, wechselte `form.typ` vom Sentinel-Wert „Sonstiges" auf den eingegebenen Buchstaben, die Bedingung wurde falsch, der Input wurde aus dem DOM entfernt. Der Select rechnete „Sonstiges" dann zwar wieder zurück (Wert nicht in der Kategorieliste → Anzeige „Sonstiges"), und der Input wurde neu gemountet — aber als frisch erzeugtes DOM-Element ohne Focus.

Fix: Der Custom-Type-Modus wird jetzt über einen eigenen `isCustomType`-Schalter gesteuert, der nicht vom Tippen abhängt. Beim ersten Auswählen von „Sonstiges" wird er aktiviert, beim Tippen bleibt er aktiv, beim Auswählen einer regulären Kategorie wird er zurückgesetzt. Der Input ist kontrolliert (`value={form.typ}`) und bleibt über den gesamten Tippvorgang im DOM. Code: `frontend/src/components/DeviceForm.tsx`.

### Bugfix: „Problem auf GitHub melden" lieferte URL too long (HTTP 414)

Der Button auf der Diagnose-Seite hat den kompletten Diagnose-Bericht (Add-on-Version, MQTT-Status, Geräte-Anzahl, letzte ~200 Log-Zeilen) als URL-Parameter `body=` an `github.com/.../issues/new` angehängt. GitHub akzeptiert solche URLs nur bis ~8 KB; reale Berichte überschreiten das immer und führten zur Fehlerseite *„Whoa there! Your request URL is too long."* — der Bug-Report-Workflow war damit blockiert.

Fix: Der Diagnose-Bericht wird beim Klick zunächst in die Zwischenablage kopiert. Anschließend öffnet sich ein leeres Issue-Template mit einer kurzen Anleitung im Body und einem `<details>`-Block, in den der User den Bericht zwischen die Backticks pastet. Wenn die Clipboard-API blockiert ist (HTTP-Kontext, alte Browser), erscheint eine Hinweisbox und kein leeres Template wird geöffnet. Code: `frontend/src/components/DiagnosticPanel.tsx`, Funktion `handleGithub`. Neue i18n-Keys `settings.diagnosticGithubPasteHint` und `settings.diagnosticGithubClipboardFailed` in allen fünf Sprachen ergänzt.

### Neu: Papierkorb sammelweise endgültig leeren

Der Papierkorb hatte einen „Alle auswählen"- und einen „Auswahl wiederherstellen"-Button, aber kein Gegenstück zum endgültigen Löschen — wer den Papierkorb leeren wollte, musste jedes Gerät einzeln über den „Endgültig löschen"-Button entfernen.

Neu: Bei aktiver Auswahl erscheint neben „Wiederherstellen" ein roter „Endgültig löschen"-Button (mit Zwei-Klick-Bestätigung). Alle auswählen + endgültig löschen leert damit den kompletten Papierkorb in einem Schritt. Server-seitig entfernt der neue Endpoint `POST /devices/trash/purge` ausschließlich Geräte, die wirklich im Papierkorb liegen (`deleted_at IS NOT NULL`) — eine versehentlich mitgeschickte UUID eines aktiven Geräts kann nichts löschen. Zugehörige Fotos, Dokumente und Anhänge werden vor dem Gerät entfernt (Fremdschlüssel ohne `ON DELETE CASCADE`). Neue i18n-Keys `trash.bulkPurge` und `trash.bulkPurgeConfirm` in allen fünf Sprachen ergänzt.

### Bugfix: Links ohne Schema liefen im Ingress-iframe auf 401

Ein als `heise.de` oder `www.heise.de` eingegebener Link wurde unverändert gespeichert und als relativer Verweis gerendert. Im HA-Ingress-iframe löst ein relativer Link gegen den Add-on-Pfad auf und liefert 401 — der Link wirkte kaputt.

Fix: Beim Speichern wird ein fehlendes Schema ergänzt (`heise.de` → `https://heise.de`); `http(s)://`, `mailto:` und `tel:` bleiben unangetastet, `//host` bekommt `https:`. Bereits gespeicherte Alt-Links werden zusätzlich beim Anzeigen absolut gemacht, sodass auch bestehende Einträge ohne Re-Import funktionieren. Code: `backend/app/routers/documents.py`, `frontend/src/components/DeviceDetail.tsx`.

### Migration

Keine. Alle Fixes wirken sofort beim nächsten Add-on-Update; neue Links werden korrekt gespeichert, alte beim Anzeigen repariert.

## 2.6.4

Bugfix-Release. Zwei Korrekturen am „Nur Hauptgeräte"-Filter, die zusammen verhindert haben, dass die Geräteliste in MQTT-/Zigbee-/Z-Wave-/Matter-Setups noch sinnvoll nutzbar war, sobald der Filter einmal aktiviert war.

### Bugfix: „Nur Hauptgeräte"-Filter blendete echte Hardware-Geräte aus

Der Filter sollte ursprünglich nur Hardware-Multi-Channel-Setups zusammenklappen — z.B. Shelly 2PM, das in HA als Hauptgerät plus zwei Sub-Channels erscheint, oder Bosch SHC mit angebundenen Thermostaten. Geräte mit gesetztem `parent_uuid` wurden ausgeblendet, alles andere blieb sichtbar.

HA verwendet `via_device_id` (woraus wir `parent_uuid` ableiten) aber auch für eine zweite Sache: Routing-Hubs. Zigbee2MQTT setzt die Bridge als Parent für jedes angebundene Gerät, ZHA tut das mit dem Coordinator, Z-Wave-JS mit dem Stick, Matter-Server mit dem Server-Add-on. Heißt: alle Hue-Lampen, IKEA-Tradfri-Sensoren, Aqara-Schalter etc. haben in einem Standard-Setup eine `parent_uuid`, die auf eine Software-Bridge zeigt — obwohl sie eigene physische Geräte sind.

In der Praxis: bei einem Setup mit 30 Z2M-Lampen und 1 Bridge zeigte der Hauptgeräte-Filter eine Liste mit der Bridge — alle 30 Lampen waren weg. Das ist genau die falsche Richtung.

Fix: Der Filter behandelt jetzt Geräte mit Integration `mqtt`, `zha`, `zwave_js` oder `matter` als Hauptgeräte, auch wenn sie eine `parent_uuid` haben. Hardware-Multi-Channel-Setups (Shelly, Bosch SHC etc.) verhalten sich unverändert — diese Integrations sind nicht in der Allowlist und werden weiterhin korrekt collapsed. Code: `frontend/src/hooks/useDevices.ts`.

### Bugfix: „Filter zurücksetzen" hat den Hauptgeräte-Toggle ignoriert

Wenn die Geräteliste durch einen aktiven Filter leer war, erschien ein „Filter zurücksetzen"-Button. Der prüfte aber nur die acht „klassischen" Filter (Suche, Typ, Netzwerk, Stromversorgung, Garantie, Integration, Hersteller, Standort) — den Hauptgeräte-Toggle hat er weder bei der Sichtbarkeit berücksichtigt noch bei Klick zurückgesetzt. Effekt: war der Hauptgeräte-Filter alleinige Ursache der leeren Liste, gab es entweder gar keinen Reset-Button (unsichtbar), oder ein Klick darauf brachte nichts (Toggle blieb an).

Fix: Sichtbarkeitsprüfung und onClick-Handler in `frontend/src/components/DeviceList.tsx` schließen `parentsOnly` jetzt mit ein.

### Migration

Keine. Der Fix wird beim nächsten Add-on-Update wirksam, kein Re-Import nötig — die Filterlogik liest bestehende Felder (`parent_uuid`, `integration`) aus der lokalen IndexedDB.

## 2.6.3

Bugfix-Release. Eine gezielte Korrektur am „In HA anzeigen"-Button für die HA Companion App auf Tablets.

### Bugfix: „In HA anzeigen" sprang auf manchen Tablets in den System-Browser

In der HA Companion App auf Mobilgeräten soll der Button die Geräte-Detailseite *innerhalb* der App öffnen. Auf einem Galaxy-Tab-Setup mit Android 16 Companion 2026.4.4 (UA enthält `Home Assistant/2026.4.4-21576`) hat das nicht funktioniert: Der Klick verließ die WebView, der Browser öffnete sich, der User landete im HA-Login.

Bisher hat der Code im Companion-Fall `window.top.location.href` aus dem Ingress-iframe heraus gesetzt. Das funktioniert auf Handy-Companion zuverlässig, schlägt aber auf der Tablet-WebView durch zum Link-Interceptor des System-Browsers — vermutlich, weil die Tablet-Companion Top-Frame-Navigation aus einem Ingress-iframe als externe Navigation klassifiziert.

Fix: Im Companion-Fall (UA matcht `/Home\s*Assistant/i`) wird die Navigation jetzt über das offizielle Deep-Link-Schema `homeassistant://navigate/<path>` ausgelöst. Das OS reicht die URL an die Companion App weiter, die nativ in den Geräte-Screen navigiert — ohne den WebView-Stack zu verlassen. Die Geräteverwaltung-Ingress-Session bleibt im Hintergrund stehen, der Rückweg geht über die Back-Geste. Außerhalb der Companion (Desktop/Browser) bleibt das Verhalten unverändert (`window.open` in neuem Tab).

Code: `frontend/src/components/DeviceDetail.tsx`, Funktion `openInHA`.

## 2.6.2

Bugfix-Release. Drei Korrekturen rund um Diagnose-Bericht, HA-Import-Feedback und MQTT-Auth-Setup. Auslöser war ein Community-Bug-Report, dessen mitgeschickter Diagnose-Bericht eine wichtige Information über den Auth-Status verschluckt hatte.

### Bugfix: Diagnose-Bericht hat „MQTT Auth: ja/nein" geschwärzt

Der Diagnose-Bericht generiert eine Konfigurations-Zeile mit dem Wortlaut `MQTT Auth: ja` oder `MQTT Auth: nein` — als Hinweis darauf, ob MQTT-Credentials konfiguriert sind. Die Schutz-Regex, die Klartext-Credentials in den ausgehenden Berichten unkenntlich macht, hat das Wort `auth` zu breit erkannt und das nachfolgende Wort durch `[REDACTED]` ersetzt. In Bug-Reports stand dann immer `MQTT Auth: [REDACTED]` — auch wenn der User gar keine Credentials konfiguriert hatte. Genau die Information, die wir bei Auth-Problemen am dringendsten brauchen, war damit unsichtbar.

Fix: Der Keyword-Filter in `_REDACT_PATTERNS` (`backend/app/main.py`) trifft jetzt nur noch explizite Credential-Schlüssel — `authorization`, `auth_key`, `auth_token`, `auth-key`, `auth-token`. Das ungebundene Wort `auth` ist raus. Bearer-Tokens werden weiterhin durch das dedizierte Bearer-Pattern abgefangen, Header wie `Authorization: Bearer …` bleiben also korrekt geschwärzt. 11 neue Regressionstests in `test_diagnostic_redaction.py` prüfen positive (Credentials-Schwärzung weiter aktiv) und negative Fälle (`MQTT Auth: ja` bleibt sichtbar, `Authentication failed` bleibt unverändert).

### Bugfix: HA-Import-Resultat zeigte nicht, was wirklich passiert ist

Wenn der HA-Import keine neuen Geräte fand (z. B. weil bereits alle in der Inventory sind), zeigte das Frontend bisher nur „0 importiert, X Duplikate übersprungen (von Y HA-Geräten)". Aus User-Sicht las sich das wie ein Fehlschlag, obwohl das Verhalten korrekt ist. Außerdem hat das Frontend den vom Backend zurückgegebenen Bucket `skipped_no_name` komplett ignoriert — Geräte ohne sinnvollen Namen verschwanden in einem unsichtbaren Bucket, sodass die Summe der angezeigten Zahlen kleiner als `total_ha_devices` war. Drittens waren die Sonderpfade `haImportAllDuplicates` und `haImportAllNonPhysical` faktisch unerreichbar, weil sie auf `duplicates === total` bzw. `nonPhysical === total` prüften — Bedingungen, die in jeder realen Installation mit gemischten Buckets nie zutrafen.

Fix: Neuer einheitlicher Output mit klarer Hauptzeile und optionaler Aufschlüsselung in Klammern.

- Hauptzeile: „X neue Geräte importiert (Y HA-Geräte geprüft)" oder „Kein neues Gerät hinzugefügt — Y HA-Geräte geprüft".
- Aufschlüsselung in Klammern: bereits bekannt · nicht-physisch · ohne Namen — jeweils nur, wenn der Bucket > 0 ist.

Neue i18n-Keys: `haImportNewHeadline`, `haImportNoNewHeadline`, `haImportPartDuplicates`, `haImportPartNonPhysical`, `haImportPartNoName`. Alle 5 Sprachen synchron (DE/EN/ES/FR/RU). Die alten Strings (`haImportResult`, `haImportAllDuplicates`, `haImportAllNonPhysical`, `haImportSkippedNonPhysical`) bleiben für Rückwärtskompatibilität in den i18n-Dateien, werden aber nicht mehr genutzt.

### Bugfix: MQTT-Setup-Hinweis bei leerem User

Wenn das Add-on weder eine `mqtt_user`-Add-on-Option findet noch via Supervisor-MQTT-Service-Discovery Credentials zugewiesen bekommt, läuft `aiomqtt.connect()` als anonymer Client gegen den Broker. Mosquitto mit Default-ACL lehnt das mit `[code:135] Not authorized` ab, was der User als kryptischen Stack-Trace im Backend-Log Stunden später sieht — der eigentliche Verursacher (`GV_MQTT_USER` ist leer) steht zu dem Zeitpunkt schon längst aus dem Sichtfeld.

Fix: `addon/run.sh` schreibt jetzt direkt nach der MQTT-Host-Zeile eine deutlich sichtbare `WARNING:`-Zeile in das Add-on-Log, wenn `GV_MQTT_USER` leer ist — inklusive zwei konkreter Lösungswege (Add-on-Option `mqtt_user` setzen oder Mosquitto-Add-on als Supervisor-MQTT-Service einbinden) und einem Hinweis darauf, dass anonymous-Verbindungen mit `allow_anonymous true` legitim sein können. Der Add-on-Start läuft normal weiter, aber die Diagnose ist sofort nachvollziehbar.

### Migration

Keine. Bei aktualisierten Add-on-Instanzen erscheinen die neuen Meldungen ab dem nächsten Start, Diagnose-Berichte zeigen `MQTT Auth: ja/nein` wieder im Klartext.

## 2.6.1

Bugfix-Release: behebt ein Cache-Problem, durch das ein zweiter Browser nach einem Update auf v2.6.0 noch das alte Frontend-Bundle ausgeliefert bekam — die neuen Features (Filter „Nur Hauptgeräte", Child→Parent-Switching) erschienen dann erst nach manuellem Hard-Reload.

### Bugfix: SPA-Cache-Header für `index.html`

Im Add-on-Nginx war der `no-cache`-Header nur am exakten Match `location = /index.html` gesetzt. Der SPA-Fallback (`try_files $uri $uri/ /index.html`) liefert `index.html` aber unter beliebigen URIs (`/`, `/devices/abc`) — und für die griff der Header nicht. Browser und HA-Ingress-Proxy konnten dadurch ein altes `index.html` mit Verweisen auf alte Asset-Hashes festhalten.

Fix: SPA-Fallback in einen named location `@spa_fallback` ausgelagert, der die `Cache-Control: no-cache, no-store, must-revalidate`, `Pragma: no-cache` und `Expires: 0` Header **immer** setzt, unabhängig vom Request-URI. `manifest.json` ebenfalls auf no-cache gestellt. Dieselbe Korrektur in `deploy/nginx.conf`.

Hashed Asset-Bundles (`*.js`, `*.css`) bleiben mit `expires 30d; immutable` aggressiv gecacht — das Cache-Busting läuft weiter über die Vite-Hash-Filenames im Build-Output, was ja schon vorher korrekt war. Es fehlte nur die Zustellgarantie für ein frisches `index.html`, das auf die aktuellen Hashes zeigt.

### Migration

Keine. Beim nächsten Add-on-Update kommt der Fix automatisch. Bestehende Browser, die bereits ein altes `index.html` gecacht haben, bekommen mit dem Update ein frisches HTML mit den richtigen Hashes — ein Hard-Reload ist einmalig nötig, falls der Browser die alten Header-Direktiven noch respektiert (Strg+F5 / Cmd+Shift+R).

## 2.6.0

UX-Release. Sammelt Forum-Feedback aus den ersten Tagen nach v2.5.3 zu drei akuten Bugs und sieben Verbesserungen, plus erstes dediziertes Benutzerhandbuch.

### Neu: Benutzerhandbuch + Settings-Link

Das wiederkehrende Forum-Muster „dieser Toggle, was tut der eigentlich?" hat ein zentrales Handbuch unter `docs/HANDBUCH.md` bekommen, mit den im Forum am häufigsten erfragten Themen: MQTT-Discovery (was passiert beim Aktivieren, wann sinnvoll, wie aufräumen), Multi-Channel-Geräte, Versicherungs- und Nachlass-Workflows, FAQ. Im Settings-View oben rechts ein direkter Link „Handbuch öffnen", der das gerenderte Markdown auf GitHub aufmacht.

### Neu: MQTT-Discovery-Cleanup-Buttons

Community-Bericht: HA behielt nach dem Deaktivieren des MQTT-Toggles bzw. nach dem Löschen einzelner Geräte die retained Discovery-Topics. Bisher half nur MQTT Explorer mit Topic-für-Topic-Löschen. In der MQTT-Sektion der Einstellungen jetzt zwei Buttons:

- **„Verwaiste Einträge aufräumen"** — entfernt nur retained Topics von UUIDs, die nicht mehr im Inventar sind. Sicher als Routine-Aktion.
- **„Alle MQTT-Einträge entfernen"** (rot, mit Bestätigung) — räumt jede vom Add-on publizierte Discovery-Message vom Broker. Sinnvoll vor dem dauerhaften Deaktivieren von MQTT-Discovery.

Neuer Endpoint `POST /api/mqtt/purge-discovery` mit Body `{scope: "orphans"|"all"}`. Default-Scope: `orphans` (POST ohne Body löscht nichts Aktives). 5 neue Regressions-Tests.

### Neu: Beispiel-Aufklapper bei „Geräte in HA veröffentlichen"

Direkt unter dem Toggle ein einklappbarer Block „Was passiert beim Aktivieren?" mit drei konkreten Beispielen (Garantie-Sensor, Dashboard-Karte, Automation) und einem Hinweis aufs Cleanup nach dem Deaktivieren. Adressiert die wiederkehrende Einsteiger-Frage „was bringt mir das?".

### Bugs

- **Dokument- und Link-Buttons im Bearbeiten-Modus haben das Form abgesendet.** Klick auf "Dokument hochladen" oder "Link hinzufügen" sprang zurück in die Detail-Ansicht, ohne die Datei aufnehmen zu können. Ursache: HTML-Default für `<button>` innerhalb eines `<form>` ist `submit` — fehlte überall im DocumentsSection und AttachmentsSection. Fix: explizit `type="button"` an alle relevanten Buttons.
- **Zurück-Button im Untergerät landete eine Ebene zu hoch.** Bei einem Multi-Channel-Gerät (Shelly 2PM o.Ä.) drückt der Nutzer auf einem Kanal "Zurück" und wollte zurück zum Hauptgerät — landete aber direkt in der globalen Geräteliste. Jetzt: wenn `parent_uuid` gesetzt ist, springt "Zurück" zum Parent; sonst weiterhin zur Liste.
- **PDF-Export überlappte sich bei langen Notizen.** Ab ~3000 Zeichen rutschte der Header der Folgeseite in den weiterlaufenden Notes-Block hinein. fpdf2's `auto_page_break` interagiert schlecht mit dem Custom-Header bei `multi_cell`-Übergaben über die Seitengrenze. Die PDF-Notes werden jetzt nach 1000 Zeichen mit Hinweis "weiter im Excel-Export" gekappt; Excel führt den vollen Text weiterhin in einer Zelle.

### Forum-Wünsche

- **"In HA anzeigen" bleibt in der HA Companion App.** Vorher hat der Klick einen externen Browser geöffnet, der dann nach Login fragte. Jetzt erkennt das Add-on die Companion am User-Agent und navigiert die ganze App zur HA-Geräteseite — Rückkehr per Geste/Hardware-Back. Im Desktop-Browser bleibt das Verhalten "neuer Tab".
- **Toggle "Nur Hauptgeräte".** Multi-Channel-Familien (Shelly 2PM, Tuya-Hubs) blasen die Liste auf — drei Zeilen für ein physisches Gerät. Neuer Button neben der Sortierung blendet Untergeräte aus; Anzahl der versteckten Children steht im Button-Label.
- **Ungenutzte Kategorie-Chips fallen weg.** Die horizontale Kategorien-Scrollbar zeigte alle 32 Kategorien selbst bei 5 Geräten. Jetzt erscheinen nur Kategorien mit mindestens einem Gerät — der aktive Filter bleibt sichtbar, damit man ihn entfernen kann.
- **Bulk-Action-Bar konsistent.** Der Auswählen-Button war ein dezenter Textlink; die Bulk-Action-Bar tauchte erst bei einer Auswahl auf. Jetzt: "Auswählen" als Button mit Border, und im Auswahl-Modus erscheint die Action-Bar permanent (mit "Abbrechen" links und disabled-Action-Buttons rechts solange nichts ausgewählt ist) — analog zur Bottom-Bar im Detail-View.
- **Vererbung an Untergeräte.** Beim Bearbeiten eines Hauptgerätes mit Untergeräten erscheint ein Toggle "Auch auf N Untergeräte anwenden". Aktiviert wird beim Speichern Hersteller, Anschaffungsdatum, Garantie-bis, Stromversorgung und AIN-Artikelnummer per Bulk-Update auf alle Children gespiegelt. Bezeichnung, Seriennummer, MAC, IP, HA-IDs und Standort bleiben pro Kanal individuell.

### i18n

- Neue Strings (Parents-Only-Toggle + Apply-To-Children-Hint) in DE/EN/ES/FR/RU synchron.

## 2.5.3

Breites Bugfix- und UX-Release. Sammelt Community-Reports aus v2.5.1/2.5.2 plus drei während der Beta-Runde gefundene Regressions.

### Geräte löschen — MQTT-Discovery wurde nie aufgeräumt

- ``DELETE /api/devices/{uuid}`` lieferte 204, aber im Backend-Log erschien parallel ``RuntimeWarning: coroutine 'remove_device' was never awaited``. Die zugehörige MQTT-Discovery-Bereinigung lief nie, sodass HA bei aktivem MQTT-Toggle Phantom-Geräte zurückbehielt.
- Ursache: ``background_tasks.add_task(asyncio.create_task, mqtt_remove_device(uuid))`` ruft die Async-Funktion sofort auf, übergibt die Coroutine an ``asyncio.create_task`` als Argument, und niemand awaited sie. Dasselbe Anti-Pattern stand auch bei Create und Update.
- Fix: FastAPI's ``BackgroundTasks`` akzeptiert async Funktionen direkt — jetzt wird die Funktion samt Argumenten korrekt übergeben (``add_task(mqtt_remove_device, uuid)``). 4 neue Regressionstests (``test_background_tasks_await.py``).

### HA-Import auf grossen Setups (>300 Geraete)

- ``POST /api/ha/import-devices`` blockierte bei 388+ Geraeten laenger als das HA-Ingress-HTTP-Timeout. Der Client sah ``502 Bad Gateway``, obwohl der Import serverseitig weiterlief.
- Der Import laeuft jetzt als Background-Task, der Endpoint kehrt sofort mit ``{"status": "started"}`` zurueck. Der neue Endpoint ``GET /api/ha/import-devices/status`` liefert Live-Progress (``stage``, ``progress``, ``total``, Endergebnis oder Fehlertext). Das Frontend pollt alle 2 s und zeigt einen Fortschrittsbalken.
- Nebenfund beim Debugging: Der Parent-Child-Pass hatte einen ``NameError`` (``for dev in devices:`` statt ``for dev in ha_devices:``) und hat damit seit v2.5.0 still keine ``parent_uuid``-Links geschrieben. Nach dem Fix werden Parent-Child-Beziehungen beim Re-Import korrekt gesetzt.

### Papierkorb — Bulk-Restore gab 404

- Der gruene "X wiederherstellen"-Button in der Papierkorb-Ansicht blieb wirkungslos (404 im Backend-Log), der Per-Zeilen-Button ging. Ursache: Route-Registrierungsreihenfolge — ``POST /{uuid}/restore`` war vor ``POST /bulk/restore`` registriert, FastAPI hat ``/bulk/restore`` als ``uuid="bulk"`` gematcht und 404 zurueckgegeben.
- Fix: Bulk-Route vor der UUID-Route registriert. Neue Regressionstests (``test_bulk_restore_route.py``): Route-Order-Guard und Handler-Signatur-Guard.

### Settings — Cache leeren vs. Alle Geraete loeschen getrennt

- Frueher war "Cache leeren" unklar — es hat lokale IndexedDB geleert *und* vom Server neu synchronisiert, was bei grossen Inventaren wie "alles weg" aussah. Die Aktion ist jetzt zwei klar getrennte Buttons:
  - **Cache leeren**: nur lokal (Browser-IndexedDB), Server bleibt unberuehrt. Sofort anschliessend synchronisiert der Client neu.
  - **Alle Geraete in Papierkorb**: neuer Server-Endpoint ``POST /api/devices/bulk/delete-all``, verschiebt alle aktiven Geraete in den Papierkorb (30 Tage wiederherstellbar). Snapshot wird vorab angelegt. Intended als letzter Reset-Knopf nach einem misslungenen Import.

### Donut-Charts + Count-Cards als Filter nutzbar

- Im Dashboard waren Donut- und Zaehl-Kacheln rein informativ. Jetzt wird der jeweilige Wert beim Klick als Filter uebernommen — z. B. "Klick auf den Hersteller-Donut-Slice *Intel* filtert die Geraeteliste auf alle Intel-Geraete". Per Tastatur erreichbar (``role="button"``, ``tabIndex``, Enter/Space), inkl. Cursor- und Hover-Zustand.

### DeviceList — weitere Filter-Chips

- Chip-Filter bestanden bisher nur fuer Kategorie. Neu: Chips fuer *Integration*, *Hersteller* und *Bereich*. Sichtbar ueber der Liste, klickbar mit X zum Entfernen, durch Kombination mit der Suche drillbar.

### DeviceForm — Dropdown-Listen alphabetisch

- Die Listen fuer Geraetetyp, Integration, Netzwerk und Stromquelle waren bisher in Codierungsreihenfolge. Jetzt alphabetisch per ``localeCompare`` (Locale-bewusst, damit Umlaute richtig einsortieren), wobei "Sonstiges" und "Nicht angebunden" stabil am Ende bleiben.

### Export — Feld-Picker mit Presets

- PDF- und Excel-Export haben jetzt einen Feld-Picker. Default-Preset: 10 Kernfelder. Zwei mitgelieferte Presets: **Versicherung** (Seriennummer, Kaufdatum, Preis, Garantie) und **Nachlass** (Kaufdatum, Preis, Standort, Notizen, Funktion). Auswahl wird in ``localStorage`` gespeichert.

### Device-Detail — Aufraeumarbeiten

- **Dokumente/Einbauort-Bilder in der Detail-Ansicht read-only**: Im reinen Anzeigen-Modus sind Upload-Buttons, Loeschen-Kreuze und Caption-Felder ausgeblendet. Upload/Loeschen/Umbenennen bleibt im Bearbeiten-Modus moeglich.
- **Back-Pfeil oben entfernt**: Der Zurueck-Pfeil am Titel war doppelt mit dem dedizierten Zurueck-Button unten. Jetzt nur noch der untere Button.
- **"In HA anzeigen" als eigener Button**: vorher nur als Link im Geraetenamen, oft uebersehen. Jetzt prominent in der Button-Reihe (gruen, oeffnet die HA-Geraeteseite in neuem Tab).
- **Button-Reihenfolge neu**: ``[Zurueck] [In HA anzeigen] [Bearbeiten] [Loeschen]`` — Konsens-Reihenfolge (von rechts nach links destruktiver), mit dem gruenen "In HA"-Button visuell abgehoben.
- **Foto-Dokumente mit Thumbnail**: Ist ein hochgeladenes Dokument ein Bild (``mime_type`` beginnt mit ``image/`` oder Dateiendung passt), rendert die Dokumenten-Liste ein 40×40-Vorschaubild (``w-10 h-10``, gerundet, ``object-cover``). Klick auf das Bild oeffnet die Vollansicht. Nicht-Bilder behalten das Standard-Datei-Icon.

### i18n

- Alle 5 Sprachen synchron auf den neuen Umfang (DE, EN, ES, FR, RU).

## 2.5.2

Kritischer Bugfix-Release. Zwei Community-Reports aus v2.5.1.

### HA-Import pull Self-Imports zurueck (Geraete-Verdopplung)

Vor v2.5.2 hat der HA-Importer Geraete, die das Add-on selbst via MQTT Discovery an HA publiziert, beim naechsten Re-Import wieder mit aufgenommen. Jede Import-Runde hat die Geraete-Anzahl verdoppelt (Forum-Report: 860 → 1269 → 1678 → 2087 Geraete, dieselben 20 Standorte und 1 Integration).

- Der Import filtert jetzt HA-Geraete, deren ``identifiers[*][1]`` mit ``geraeteverwaltung`` beginnt (Hub + pro Geraet). Damit werden selbst-publizierte Devices nicht mehr re-importiert, unabhaengig davon ob das MQTT-Discovery-Toggle an oder aus ist.
- Neuer einmaliger Cleanup-Endpoint ``POST /api/ha/cleanup-self-imports`` fuer Bestandsinstallationen: verschiebt alle Inventar-Zeilen, deren ``ha_device_id`` auf ein Self-Publish-Device zeigt, in den Papierkorb (30 Tage wiederherstellbar). Sinnvoll einmalig ausfuehren nach dem Update auf v2.5.2 — danach bleibt's sauber.
- 6 neue Regressionstests (``test_self_import_filter.py``).

### PUT /api/devices/{uuid} mit leerem Body: 400 → idempotent

Die Sync-Queue konnte PUT-Requests mit leerem Body aufbauen (z. B. wenn der User „Speichern" ohne Aenderung drueckt oder wenn die gleiche Aenderung schon via anderem Pfad angekommen ist). Server antwortete mit ``400 No fields to update``, der Sync-Client hat den Queue-Eintrag nie geloescht und bei jedem Sync-Tick erneut geschickt — im Forum-Log sichtbar als minuten­lange 400-Spam-Wellen.

- Server: leerer PUT-Body liefert jetzt die aktuelle Zeile zurueck (200 OK), keine Aenderung, kein ``sync_version``-Bump.
- Client: Sync-Queue ueberspringt Update-Eintraege mit leerem Payload und loescht sie lokal, damit die Wellen auch ohne Server-Roundtrip verschwinden.

### Parent-Child fuer Bestandsinstallationen

Der Zweit-Pass in ``import_ha_devices`` (``parent_uuid`` via HA ``via_device_id``) laeuft ueber *alle* HA-Registry-Devices, nicht nur die neu importierten — Bestandsinstallationen bekommen ihre Parent-Child-Links nach einem erneuten HA-Import automatisch, ohne Loeschen der bestehenden Inventar-Daten. Kein Code-Aenderung, nur Klarstellung.

## 2.5.1

Bugfix-Release. Netzwerk-Klassifikation für Geräte mit mehreren Config Entries.

### Netzwerk-Typ bei Multi-Integration-Geräten

- Geräte, die von zwei HA-Integrationen gleichzeitig erfasst werden (z. B. eine WiFi-Shelly, die von der ``shelly``-Integration gesteuert und von der ``fritz``-Integration auf dem LAN getrackt wird), wurden bisher je nach Reihenfolge der Config Entries mal als „WLAN" und mal als „LAN" klassifiziert. In Setups mit FritzBox + Shelly war das Ergebnis typischerweise „LAN" für alle WiFi-Geräte.
- Neue Logik: HA's ``primary_config_entry`` wird bevorzugt (seit HA 2024.10). Fällt das Feld weg, bevorzugen wir beim Scan aktive Steuerungs-Integrationen und demoten passive Tracker (``fritz``, ``fritzbox``, ``unifi``, ``nmap_tracker``, ``ping``, ``dhcp``, ``snmp``, ``asuswrt``, ``mikrotik``, ``keenetic_ndms2``, ``tplink_omada``, ``device_tracker``, ``bluetooth_le_tracker``, ``bluetooth_tracker``, ``ibeacon``, ``private_ble_device``, ``huawei_lte``, ``mqtt_room``).
- Greift sowohl beim Erst-Import als auch bei „Kategorien neu zuordnen". Bestandsinstallationen bekommen die korrekten Netzwerk-Typen nach einem erneuten Import (bei bereits importierten Geräten bleibt der bisherige Wert stehen — die Neuzuordnung im aktuellen v2.5.0-UI klassifiziert nur den Typ, nicht das Netzwerk).
- Neuer Regressionstest-Satz ``test_primary_integration.py`` mit 9 Tests deckt die typischen Szenarien ab.

## 2.5.0

Großes Feature-Release. Bündelt mehrere offene Community-Wünsche aus dem HA-Forum in einer einzigen Release.

### Parent-Child-Gruppierung für Multi-Kanal-Geräte

- Neue Spalte `devices.parent_uuid` plus Index. Soft-Beziehung, keine Foreign Key.
- HA-Import setzt `parent_uuid` automatisch, wenn HA ein `via_device_id` auf dem Sub-Gerät hat. Das ist genau das Shelly-2PM-Szenario: Hauptgerät plus zwei Kanal-Geräte, die HA aus Integrationssicht trennt, physisch aber eine Einheit sind.
- Neuer Endpoint `GET /api/devices/{uuid}/children` liefert alle Kinder. Device-Detail zeigt jetzt eine kompakte „Teil von …"-Zeile (wenn das Gerät ein Kind ist) plus eine „Untergeräte (N)"-Sektion (wenn es Eltern ist), beide mit klickbaren Links.
- Der Listen-Endpoint akzeptiert optional `parents_only=true`, um Kinder aus Hauptlisten rauszufiltern (vorbereitet, aber per Default noch off).

### Einbauort-Bilder pro Gerät

- Neue Tabelle `attachments` mit bis zu 20 Bildern pro Gerät à max. 10 MB.
- Separat von der bestehenden `photos`-Tabelle — das ist die „primäre Geräte-Aufnahme", Attachments sind viele, mit Beschriftung, für Einbauort-Doku („Schalter hinter Abdeckung, unter Bett"). Dateinamen-Präfix `att_` im Shared-Photos-Dir.
- CRUD-Endpoints: `POST /devices/{uuid}/attachments`, `GET /devices/{uuid}/attachments`, `GET /attachments/{uuid}`, `PATCH /attachments/{uuid}` (Caption), `DELETE /attachments/{uuid}`.
- Neue `AttachmentsSection` im DeviceDetail als Grid mit Captions und Delete-Hover-Button.

### Notizfeld prominenter

- Die Notizen-Sektion im Formular ist jetzt per Default aufgeklappt statt zugeklappt. Feld hat 5 Zeilen statt 3 und ist manuell resizebar (`resize-y`).
- Neuer Placeholder-Text gibt klare Hinweise auf typische Use-Cases (Nachlass, Versicherung, Einbauort, Kaufbeleg-Nummer).

### Pro-Gerät-Änderungshistorie mit Revert

- Neue Tabelle `device_history` mit Indexen auf `device_uuid` und `changed_at`. Protokolliert pro Feld-Änderung: alt, neu, Quelle (`user` / `ha_import` / `recategorize` / `bulk` / `restore` / `revert`), Zeitstempel.
- Recording-Hook in: Single-Update (`PUT /devices/{uuid}`), Bulk-Update (`PUT /devices/bulk/update`), Recategorize (beide Endpoints). 22 Felder werden protokolliert; interne Bookkeeping-Felder wie `updated_at` oder `sync_version` nicht.
- Neue Endpoints: `GET /api/devices/{uuid}/history` (newest-first, max. 500), `POST /api/devices/{uuid}/history/{id}/revert` (setzt die einzelne Änderung zurück, protokolliert den Revert selbst als `source='revert'`).
- Neue `HistorySection` im DeviceDetail als einklappbares `<details>`, lazy-loaded beim ersten Öffnen. Pro Zeile: Feldname, Quelle-Badge, alt→neu, Zeitstempel, „Zurück"-Button.

### Wählbare Exportfelder mit Presets

- `GET /api/export/xlsx` und `GET /api/export/pdf` akzeptieren jetzt `fields=...` als Komma-Liste — nur diese Felder landen im Export.
- Neuer Endpoint `GET /api/export/presets` listet vordefinierte Field-Sets. v2.5.0 startet mit zwei Presets: **Versicherung** (Basisdaten für Schadensfall) und **Nachlass** (erweitert um Standort, Netzwerk, Einbaudetails).
- Neue `ExportPicker`-Komponente als Modal mit Preset-Buttons plus 22 Einzel-Checkboxes. Die letzte Auswahl wird in `localStorage` gemerkt.
- In den Einstellungen ersetzt ein „PDF / Excel exportieren..."-Button den bisherigen direkten PDF-Export. Der JSON-Export-Button bleibt unverändert.

### Sort-Dropdown in der Geräteliste

- Neues Sort-Select oben auf der Liste (neben dem Geräte-Zähler) mit 7 Sortierungen: zuletzt geändert (Default), Name A→Z / Z→A, Typ, Hersteller, Standort, Garantie bald ablaufend.
- Auswahl wird in `sessionStorage` persistiert.
- Client-seitig sortiert via `useDevices({ sort })` — keine Server-Roundtrips.

### i18n

- 36 neue Keys pro Sprache in allen 5 Sprachdateien (DE/EN/ES/FR/RU), synchron.

### DB-Migration

- Drei Ergänzungen in `_migrate_db`:
  - `devices.parent_uuid` + Index
  - Neue `device_history`-Tabelle mit zwei Indexen
  - Neue `attachments`-Tabelle mit Geräte-Index
- Migration ist idempotent (Existenz-Checks), kein Schema-Reset erforderlich.

## 2.4.4

Kleine UX-Nachbesserungen aus dem HA-Forum. Keine neuen Features, nur Schliffarbeiten.

- **Dark-Mode-Fix „Neue Kategorie"-Eingabefeld**: das Input in Einstellungen → Kategorien verwalten hatte im Dark-Mode keine Text-Color-Klasse. Folge: schwarzer Text auf dunkelgrauem Hintergrund, praktisch unleserlich. Jetzt `text-gray-900 dark:text-gray-100` plus passende Placeholder-Farbe. Gleiche Lücke beim Rename-Inline-Input mit behoben.
- **Papierkorb + Datenbank-Schnappschüsse default eingeklappt**: beide Sektionen in den Einstellungen sind jetzt `<details>`-Collapsibles mit rotierendem Chevron. Spart Scrollen zur nächsten Sektion, wenn man sie gerade nicht braucht — die meisten Sessions öffnen sie nicht. Titel-Text bleibt sichtbar, Inhalt klappt auf erstem Klick auf.

## 2.4.3

Vorschau-Release für „Kategorien neu zuordnen". Statt dass der Classifier blind 500 Geräte umschreibt und dabei 200 falsch macht, kann der User jetzt sehen **was** geändert würde, **warum**, und nur die bestätigten Vorschläge anwenden.

### Preview-Endpoint + Cherry-Pick

- Neuer Endpoint `POST /api/ha/recategorize/preview` berechnet für jedes HA-importierte Gerät den Vorschlag, ohne die Datenbank anzufassen. Liefert Liste mit `{uuid, bezeichnung, hersteller, modell, old_type, new_type, evidence}`.
- Neuer Endpoint `POST /api/ha/recategorize/apply` nimmt eine bestätigte Teilmenge `{uuid, expected_new_type}` und wendet nur diese an. TOCTOU-Schutz: wenn der Classifier zwischen Preview und Apply einen anderen Vorschlag hat (z.B. weil der User in HA inzwischen etwas geändert hat), wird das Gerät übersprungen.
- Beide Endpoints akzeptieren optional `{uuids: [...]}` als Filter — bereitet die Bulk-Aktion aus der Geräteliste vor.

### Evidenz-Spalte (Klassifikator wird transparent)

Jeder Vorschlag kommt mit einer kurzen Begründung, woher der vorgeschlagene Typ stammt:

- `device_class=smoke on binary_sensor` — klarer Treffer aus der HA-device_class
- `domain=light` / `domain=climate` / etc. — HA-Entity-Domain als Signal
- `manufacturer=ikea + name pattern (word-boundary)` — Hersteller-Match mit Wortgrenze
- `name match: tv/fernseher (no device_class/domain hint)` — Last-Resort Name-Match, typischer Fall für Fehltreffer (z. B. ein „Fernseher"-Zigbee-Plug, der eigentlich eine Steckdose ist)
- `integration=hue` — Integration-basierter Kurzschluss
- `no matching signal — default` — fällt auf „Sonstiges" zurück

Macht den bisher Black-Box-Classifier inspizierbar und gibt dem User die Chance, systematische Fehltreffer zu erkennen, bevor sie angewendet werden.

### UI: Vorschau-Dialog

- Neue Komponente `RecategorizePreview.tsx` als Full-Screen-Modal mit Tabelle. Jede Zeile zeigt Gerätename, Hersteller/Modell, alte Kategorie → vorgeschlagene Kategorie und die Evidenz (monospace, gut scanbar).
- Alle Vorschläge sind standardmäßig angehakt. User kann einzeln abhaken oder per Filter-Textfeld nach Name, Hersteller, Typ oder Begründung filtern und dann gezielt alle gefilterten ab-/anhaken.
- Summary-Zeile zeigt live wie viele Vorschläge anstehen und wie viele aktuell ausgewählt sind.
- „Anwenden"-Button ist deaktiviert wenn null Vorschläge ausgewählt sind, ansonsten zeigt er die Anzahl (`Apply {count}`).
- „Kategorien neu zuordnen" in den Einstellungen startet jetzt standardmäßig die Vorschau. Der Legacy-„Alles direkt anwenden"-Pfad ist hinter ein `<details>`-Disclosure weggeklappt, sollte aber noch funktionieren (jetzt auch mit optionalem UUID-Filter und Snapshot).

### Backend-Refaktor

- `_guess_device_type` gibt jetzt zusätzlich einen Evidenz-String zurück. Der bisherige String-Rückgabewert ist als dünner Wrapper `_guess_device_type(...)` erhalten, sodass bestehende Aufrufer unverändert weiterlaufen.
- Neue Helper `_load_recategorize_context` + `_classify_row` teilen sich Preview, Apply und den Legacy-Recategorize-Endpoint — keine Duplikation der HA-Registry-Plumbing.

### i18n

- 13 neue Keys pro Sprache (`recategorize.*`) in DE/EN/ES/FR/RU, synchron.

## 2.4.2

Sicherheitsnetz-Release. Destruktive Aktionen sind jetzt rückrollbar. „Kategorien neu zuordnen" kann bei 500 Geräten 300 richtig und 200 falsch machen — vorher gab es keinen Weg zurück.

### Rückgängig-Toast nach Löschen

- Nach Einzel-Löschen und Bulk-Löschen erscheint am unteren Bildschirmrand 6 Sekunden lang ein „Rückgängig"-Toast im Gmail-Stil. Ein Klick darauf stellt das Gerät (oder alle markierten Geräte) komplett wieder her: Server-seitig über `restore`, lokal durch Wieder-Einfügen in IndexedDB aus einem In-Memory-Cache.
- Toast wird zentral über `UndoToastHost` am App-Root gerendert; Aufrufer-Seite nutzt die Funktion `showUndoToast(message, onUndo)` ohne Prop-Drilling.
- Übersetzt in DE/EN/ES/FR/RU (3 Keys).

### Papierkorb für gelöschte Geräte

- Neuer Bereich „Papierkorb" in den Einstellungen zeigt alle soft-gelöschten Geräte mit Lösch-Datum, Typ, Hersteller und Standort.
- „Wiederherstellen"-Button pro Gerät, plus Mehrfachauswahl für Bulk-Wiederherstellen. Fotos, die beim Löschen mit entfernt wurden, werden beim Restore automatisch mit zurückgeholt.
- „Endgültig löschen"-Button (mit Zwei-Tap-Bestätigung) entfernt Gerät inklusive Fotos-Rows aus der DB — nur auf bereits soft-gelöschten Einträgen möglich.
- Neue Backend-Endpoints: `GET /api/devices/trash/list`, `POST /api/devices/{uuid}/restore`, `POST /api/devices/bulk/restore`, `DELETE /api/devices/trash/{uuid}`.

### Automatische Datenbank-Schnappschüsse

- Vor jeder der folgenden Aktionen wird automatisch eine Kopie der SQLite-Datenbank erstellt: „Kategorien neu zuordnen", Bulk-Bearbeiten, Bulk-Löschen, Excel-Import mit „Ersetzen", Löschen einer Kategorie (sofern Geräte betroffen sind).
- Schnappschüsse liegen in `/data/db/snapshots/<ISO-Zeitstempel>_<op>.db`. Technisch wird `VACUUM INTO` verwendet — saubere Kopie ohne WAL-Residuen. Fallback auf `shutil.copy2` bei älteren SQLite-Versionen.
- Neuer Bereich „Datenbank-Schnappschüsse" in den Einstellungen: zeigt die letzten Schnappschüsse mit Aktions-Typ, Alter, Größe und Notiz. Wiederherstellen-Button pro Eintrag mit Zwei-Tap-Bestätigung. Einzelne Schnappschüsse können manuell gelöscht werden.
- Beim Wiederherstellen wird zuerst der aktuelle Stand selbst als Schnappschuss gesichert (`pre_restore`-Tag), sodass auch der Restore rückrollbar ist.
- Aufbewahrung: die letzten 10 Schnappschüsse oder 30 Tage, je nachdem was zuerst greift. Ältere werden automatisch gelöscht.
- Sicherheit: Pfad-Traversal in Dateinamen wird abgewiesen (`/`, `\`, `..`).
- Snapshot-Erstellung ist ausnahmesicher — wenn das Schreiben aus irgendeinem Grund fehlschlägt (voller Datenträger, Read-only-Filesystem), wird die eigentliche destruktive Aktion trotzdem ausgeführt, nur ohne Rückroll-Netz. Warnung landet im Add-on-Log.

### Backend

- Neuer Service `backend/app/services/snapshots.py`: `create_snapshot(op)`, `list_snapshots()`, `restore_snapshot(filename)`, `delete_snapshot(filename)`, intern `_prune()`.
- Neuer Router `backend/app/routers/snapshots.py` mit `GET /api/snapshots`, `POST /api/snapshots/{filename}/restore`, `DELETE /api/snapshots/{filename}`.
- Aufruf von `create_snapshot()` in `ha_proxy.recategorize`, `devices.bulk_update`, `devices.bulk_delete`, `import_data.import_xlsx` (replace-Pfad), `categories.delete_category` (wenn Reassign stattfindet).

### Frontend

- Neue Komponente `SnapshotManager.tsx`, eingebunden in die Einstellungen direkt unter „Kategorien verwalten".
- Zeit-Anzeige relativ („vor 5 Min", „vor 2 Std", „vor 3 Tagen") mit i18n-Pluralisierung.
- Aktions-Typ wird übersetzt angezeigt („Vor Kategorie-Neuzuordnung" statt `recategorize`).
- Neue i18n-Keys in DE/EN/ES/FR/RU: `settings.snapshots`, `settings.snapshotsDesc`, komplette `snapshots.*`-Sektion (19 Keys pro Sprache).

## 2.4.1

Hotfix-Release mit Fokus auf MQTT-Diagnose.

### MQTT

- Neue Add-on-Option `mqtt_client_id` — optionale explizite MQTT Client-ID. Leer lassen für automatische ID (bisheriges Verhalten). Brokern mit ACLs nach Client-ID kann damit eine feste ID mitgegeben werden.
- Startup-Log zeigt jetzt die verwendete Client-ID (`auto` oder gesetzter Wert).
- „MQTT-Verbindung testen" gibt die effektive Client-ID zurück und liefert bei Fehlern einen lokalisierten Troubleshooting-Hinweis (Auth/Refused/Timeout/DNS/ACL/Generic) statt nur des rohen Exception-Strings.

## 2.4.0

Großes Release, ausgelöst durch Community-Feedback aus dem HA-Forum zu v2.3.0. Bündelt MQTT-Test-Fix, HA-Import-Meldungen, Kategorie-Rewrite, Bulk-Re-Kategorisierung, Custom Categories, Auto-Match-Toggle und i18n-Audit in einer Release.

### Kategorie-Klassifikation komplett überarbeitet (device_class-first)

- Die bisherige Logik hat Gerätenamen per Substring-Match gegen Patterns wie `" tv"` oder `"steckdose"` geprüft und reihenweise falsch klassifiziert — Rauchmelder mit „TV" im Namen wurden zum Smart TV, Tuya-Regensensoren zur Steckdose, Fingerbots zur Steckdose, Samsung-Backöfen zum Smartphone.
- Der Rewrite arbeitet jetzt in dieser Priorität:
  1. HA `device_class` auf Entities (smoke→Sensor, outlet→Steckdose, tv→Smart TV, shutter→Rollladen, …)
  2. Entity-Domain (light, climate, lock, camera, vacuum, lawn_mower, …)
  3. Hersteller+Modell-Pattern mit Wort-Grenzen
  4. Name nur mit Wort-Grenzen (`\btv\b` matcht „Smart TV", nicht „Rauchmelder TV")
- Tuya-Default „Steckdose" entfernt — Tuya umfasst Plugs, Sensoren, Fingerbots, Vorhänge, Licht.
- Samsung-/Xiaomi-Default „Smartphone" entfernt — beide bauen auch Haushaltsgeräte, Sensoren, Kameras.
- 16 Unit-Tests in `backend/tests/test_device_type_classification.py` decken die gemeldeten Fehlklassifikationen als Regressionstests ab.

### „Kategorien neu zuordnen"-Button

Neuer `POST /api/ha/recategorize` + Settings-Button wendet die aktuelle Klassifikations-Logik auf alle bereits importierten HA-Geräte an. Essenziell nach dem Update — Bestandsinstallationen müssen Fehl-Zuordnungen nicht manuell korrigieren.

### Custom Categories

- Neue DB-Tabelle `device_categories` mit 32 eingebauten Kategorien plus beliebig vielen eigenen.
- CRUD-Endpoint `/api/categories`: GET/POST/PUT/DELETE.
- Neuer Abschnitt „Kategorien verwalten" in den Einstellungen zum Anlegen/Umbenennen/Löschen eigener Kategorien. Eingebaute Kategorien sind sichtbar aber nicht änderbar, damit die i18n-Keys erhalten bleiben.
- Löschen einer eigenen Kategorie mit betroffenen Geräten: alle Geräte werden automatisch auf „Sonstiges" verschoben (oder auf eine explizit angegebene Ziel-Kategorie). Zwei-Tap-Bestätigung, Meldung zeigt wie viele Geräte umgezogen wurden.
- DeviceForm und Filter nutzen die dynamische Kategorien-Liste; Fallback auf statische Liste falls Backend noch nicht geseeded ist.

### Auto-Match-Toggle

- Neuer Toggle „Auto-Kategorisierung beim Import" in den Einstellungen.
- Wenn deaktiviert, bekommen alle neuen Geräte beim HA-Import die Kategorie „Sonstiges" und werden manuell zugeordnet — für User die ihre Kategorisierung komplett selbst steuern wollen.
- Persistiert in `app_settings` (neue generische Key/Value-Tabelle für künftige Feature-Flags).
- Kriterien der Auto-Klassifizierung sind inline in den Einstellungen dokumentiert (aufklappbare Liste mit der Priorisierungs-Reihenfolge) — beantwortet die wiederholte Community-Frage „nach welchen Kriterien wird zugeordnet?".

### MQTT-Test prüft jetzt Publish-Berechtigung

- Der Test-Button hat bisher nur TCP-Connect + Auth getestet — grünes „OK" obwohl der eigentliche Publish-Sync nichts veröffentlichen konnte (typischer Fall: Broker-ACL erlaubt Connect aber kein Publish auf `homeassistant/#`).
- Test sendet jetzt zusätzlich eine leere retained-Nachricht mit QoS 1 auf `homeassistant/sensor/geraeteverwaltung/_probe/config`. QoS 1 ist essenziell — QoS 0 bekommt kein PUBACK und würde stille ACL-Verweigerung maskieren.
- Drei Ergebnis-Varianten: „Verbindung und Publish-Berechtigung", „Teilweise OK: Verbindung OK, aber Publish fehlgeschlagen (ACL?)", oder Fehler mit Typ und Meldung.

### HA-Import-Feedback bei 0 Geräten

- Bisher zeigte das UI stumm „0 importiert, 0 Duplikate übersprungen" ohne Erklärung.
- Drei neue spezifische Meldungen: „Keine HA-Geräte gefunden — Verbindung/Token prüfen", „Alle {total} HA-Geräte sind bereits importiert", „Alle {total} HA-Einträge waren nicht-physisch".
- Strukturierte Backend-Fehler (`status: "error"`) werden mit `message` angehängt; Per-Device-Fehler aus der Import-Schleife als „(N errors — see logs)"-Suffix.

### i18n-Audit

- `settings.mqttTestButton` und `settings.mqttToggleFailed` fehlten in allen 5 Sprachen (erschienen im UI als roher Key).
- Komplette Support- & Diagnose-Sektion aus v2.2.6 war nur in DE+EN, ~25 Keys als Rohtext in ES/FR/RU.
- Plus 6 Keys für Re-Kategorisierung, 14 Keys für Custom Categories, 6 Keys für Auto-Match-Toggle mit Kriterien-Erklärung.
- Alle 5 Sprachdateien jetzt auf 330 Keys synchronisiert in identischer Reihenfolge.

## 2.3.0

- **Donut-Filter auf der Geräteliste (Variante B)**: Die vier Übersichts-Donuts (Nach Typ, Nach Netzwerk, Nach Stromversorgung, Garantie-Status) erscheinen jetzt auch oben auf der Geräteliste als kompakte, horizontal scrollbare Mini-Charts. Segment-Klick wechselt den Filter direkt — kein Zurückspringen zum Dashboard mehr. Filter-Chip mit X-Button zum Entfernen bleibt, der „Filter zurücksetzen"-Button räumt alle neuen Filter.
- **Panel-Pfad Warnung**: Wenn die App über die HA-Sidebar (Panel-Pfad `/app/<slug>` oder `/<slug>`) geöffnet wird, erscheint oben ein gelber Warnbanner — Schreibzugriffe scheitern dort mit HTTP 405, weil HA-Panels nur GET erlauben. Der Banner verlinkt direkt auf die funktionierende Ingress-URL (`/hassio/addon/geraeteverwaltung/ingress`).
- **Inline-Bestätigung statt confirm()**: Bulk-Löschen nutzt jetzt eine Zwei-Tap-Bestätigung (Button wird rot, Text „Nochmal tippen zum Löschen"). `window.confirm()` wurde im HA-Ingress-iFrame blockiert — jetzt funktioniert Löschen auch dort.
- **Health-Endpoint Version dynamisch**: `APP_VERSION` wird aus der `ADDON_VERSION` Build-Arg (CI) bzw. aus `addon/config.yaml` gelesen, statt hartkodiert. Health-Endpoint meldet jetzt immer die tatsächliche Add-on-Version.
- **Bulk-Action-Buttons vertikal zentriert**: Die Buttons in der Bulk-Bar richten sich jetzt mit `items-center` am Container aus — keine gekippte Ausrichtung mehr.
- **CI-Build mit piwheels**: `pip install` nutzt `https://www.piwheels.org/simple` als zusätzlichen Index. armv7/aarch64 bekommen damit vorgebaute Wheels für `aiohttp`/`Pillow`, der QEMU-Compile-Schritt entfällt (erwartete Build-Zeit-Reduktion ~40-50%). Fallback auf Source-Compile bleibt erhalten, falls ein Wheel fehlt.

## 2.2.8

- **Dashboard-Donuts klickbar**: Segmente in „Nach Typ", „Nach Netzwerk", „Nach Stromversorgung" und „Garantie-Status" sind jetzt anklickbar. Ein Klick filtert die Geräteliste direkt auf den gewählten Wert (z. B. „Garantie-Status: Abgelaufen" oder „Netzwerk: WLAN"). In der Geräteliste erscheint ein Filter-Chip mit X-Button zum Entfernen; der „Filter zurücksetzen"-Button räumt auch die neuen Filter. Cursor wird beim Hover über ein Segment zum Zeigefinger.

## 2.2.7

- **Fix: Lemon-Squeezy-Aktivierung meldete fälschlich „invalid license key"**: Der Backend-Proxy hat `store_id` und `product_id` im falschen Objekt der LS-API-Antwort gesucht (`license_key` statt `meta`). Die Felder waren dort nicht vorhanden (→ 0), der anschließende Store-/Product-Check schlug daher immer fehl und das Add-on zeigte „invalid license key". Auf LS-Seite war die Aktivierung aber bereits erfolgt und hat einen Slot belegt — Nutzer liefen nach wenigen Versuchen ins Activation-Limit. Fix: korrekt aus `meta` lesen.

## 2.2.6

- **Support & Diagnose-Sektion in den Einstellungen**: Neuer Abschnitt am Ende der Einstellungen erzeugt auf Knopfdruck einen Diagnose-Bericht (Version, Architektur, MQTT-Status, DB-Zählung, die letzten ~200 Log-Zeilen eines In-Memory-Ringbuffers). Passwörter, Tokens, Bearer/JWT-Strings, IP-Adressen (letzte zwei Oktette maskiert), E-Mail-Adressen und Lizenzschlüssel werden automatisch redigiert. Optional lassen sich Gerätenamen in Logs durch „Gerät-001" usw. ersetzen. Zwei Abgabewege: „Problem auf GitHub melden" (öffnet Issue mit vorausgefülltem Body) und „In Zwischenablage kopieren" (für Forum/Mail). Vorschau vor dem Absenden. Bei fehlgeschlagenem HA-Import erscheint zusätzlich ein „Problem melden →"-Link, der direkt zur Diagnose-Sektion scrollt.

## 2.2.5

- **HA-Import robuster bei großen Setups**: Frontend-Timeout für „Home Assistant importieren" von 120 s auf 300 s erhöht (Installationen mit 500+ Geräten stiegen vorher kurz vor dem Ende aus). Backend-Import-Loop fängt pro Gerät Fehler ab — ein einzelnes defektes Device killt nicht mehr den gesamten Import-Lauf. Zusätzliche Progress-Logs (alle 50 Geräte) und eine Fehlerliste in der Import-Antwort helfen bei der Diagnose.

## 2.2.4

- **Lemon Squeezy Live-Store**: Pro-Lizenz wird jetzt über den Live-Store ausgeliefert (vorher Test-Modus). Neue Produkt-ID und neuer Checkout-Link. Lizenzschlüssel werden automatisch per E-Mail verschickt.

## 2.2.3

- **Fix armv7-Build (Teil 2)**: Für armv7 fehlen Prebuilt-Wheels einiger C-Extension-Pakete (`aiohttp`, `Pillow`). Dockerfile installiert daher Build-Tools (`build-essential`, `libffi-dev`, `libjpeg-dev`, `zlib1g-dev`), führt den pip-Install durch und purged die Build-Tools danach wieder — Runtime-Libs (`libjpeg62-turbo`, `zlib1g`) bleiben. `uvicorn[standard]` → `uvicorn` (entfernt `uvloop`/`httptools` komplett, die sich auf armv7 ebenfalls nicht bauen ließen und für unseren Use-Case nicht benötigt werden).

## 2.2.2

- **Fix armv7-Build**: Base-Image von `python:3.12-alpine` auf `python:3.12-slim` (Debian) umgestellt. Alpine/musllinux hat keine vorgebauten Wheels für Rust-basierte Abhängigkeiten (z. B. `pydantic-core`), was den armv7-Release-Build unter QEMU brechen ließ. Mit Debian-Base existieren manylinux-Wheels für alle drei Architekturen.

## 2.2.1

- **Build-Pipeline**: Frontend wird in CI jetzt einmalig nativ gebaut und als Artifact zwischen den Architektur-Jobs geteilt. Der bisherige doppelte (und unter QEMU emulierte) Frontend-Build im Dockerfile entfällt — Release-Builds sind damit deutlich schneller. Lokaler Build benötigt jetzt `cd frontend && npm ci && npm run build` vor `docker build` (bisher implizit).

## 2.2.0

- **Multi-Architektur**: Add-on unterstützt jetzt `amd64`, `aarch64` und `armv7` (vorher nur `amd64`). Damit wird der Install-Button in Home Assistant auch auf Raspberry Pi 3/4/5 und ARM-basierten NAS aktiv.
- **MQTT Discovery Toggle persistiert zuverlässig**: Das „HA Assistant Integration"-Flag wurde bisher nach einem View-Wechsel wieder auf AUS gesetzt, wenn das Speichern serverseitig fehlschlug. Jetzt ist der Backend-Zustand Source-of-Truth; Fehler beim Speichern werden als Hinweis in der UI angezeigt.
- **Externer MQTT-Broker**: Verbindungsaufbau zu externen Brokern (nicht nur `core-mosquitto`) funktioniert zuverlässig. Einstellungen `mqtt_host`, `mqtt_port`, `mqtt_user`, `mqtt_password` aus den Add-on-Optionen werden sauber übernommen.
- **Diagnose-Logs beim Start**: Add-on-Log enthält jetzt TCP-Reachability-Check und – bei aktiver Discovery – einen expliziten `MQTT connect OK/FAILED`-Eintrag mit Fehlertyp (z. B. `AuthenticationError`, `ConnectionRefusedError`, `TimeoutError`). Ersetzt die bisher stumme Fehlerbehandlung.
- **„Test MQTT connection"-Button** in den Einstellungen: Prüft Broker-Verbindung auf Knopfdruck und zeigt Ergebnis direkt in der UI.
- **Aufgeräumtes Error-Logging**: MQTT-Fehler (publish/remove) enthalten jetzt Broker-Host und Exception-Typ, nicht nur eine Kurzmeldung.

## 2.0.0

- **Lemon Squeezy Store**: Pro-Lizenz jetzt über derregner.lemonsqueezy.com erhältlich (9,99 € Einmalkauf, sofortige Schlüssel-Lieferung per E-Mail)
- **Kaufen-Button**: Direktlink zum Checkout in der Lizenz-Sektion (Einstellungen)
- **Passwort-Toggle**: Lizenzschlüssel wird standardmäßig verborgen angezeigt, per Klick einblendbar
- **Inline-Bestätigung**: Kritische Aktionen (Daten löschen, HA-Import, MQTT aktivieren) erfordern jetzt einen zweiten Klick statt browser-nativer Dialoge (blockierten HA Ingress)
- **Add-on Optionen**: Lemon Squeezy Keys in `license_key` werden korrekt erkannt (kein Punkt → LS-Typ)
- **Dashboard Charts**: Donut-Diagramme für Gerätetyp, Netzwerk, Stromversorgung, Garantiestatus
- **Dark Mode**: Umschalter in den Einstellungen, vollständiges Dark Theme
- **PDF Export**: Versicherungsdokumentation mit Gerätetabelle und Detailseiten
- **Bulk-Bearbeitung**: Mehrere Geräte auswählen, Typ/Integration ändern, Bulk-Löschen
- **MQTT Discovery**: Inventar-Geräte als HA-Entities veröffentlichen (Garantie-Sensoren, Standort usw.)
- **Onboarding**: „In Home Assistant einrichten"-Button mit Deep-Links zu Integrationen

## 1.5.0

- Lemon Squeezy integration for Pro license purchases (automatic key delivery)
- License activation now supports both legacy keys and Lemon Squeezy keys
- Deactivation frees up activation slot for device transfers
- Offline fallback: cached license works without internet after initial activation
- Backend proxy for secure license validation (store/product ID verification)

## 1.3.11
n## 1.3.12

- Fix: Areas-API gibt jetzt korrekt floor_id zurück (area_floor() existiert nicht, nutzt jetzt floor_areas() Lookup)

- Bereiche werden jetzt nach HA-Etagen gruppiert (OG, UG, Garten, 19a OG etc.)
- Backend liefert floor_id pro Bereich mit (war vorher nicht enthalten)

## 1.3.10

- Fix: Bereiche werden jetzt korrekt über HA Ingress-API geladen (nutzt bestehenden API-Client)

## 1.3.9

- Bereiche/Standorte werden jetzt live aus Home Assistant geladen (echte HA-Areas statt hardcodierter Liste)
- Gruppierung nach HA-Etagen (Floors) im Standort-Dropdown
- Fallback auf Standard-Bereiche wenn HA nicht erreichbar (Offline-Modus)

## 1.3.8

- "Foto aufnehmen" öffnet jetzt direkt die Kamera (primärer Button)
- "Bild auswählen" für bestehende Bilder aus der Galerie (sekundärer Button)
- "Erneut aufnehmen" geht direkt zurück zur Kamera statt zur Auswahl
- Foto im Formular wird nicht mehr abgeschnitten (object-contain statt object-cover)
- capture="environment" entfernt (funktioniert nicht in HA Ingress-iframe)

## 1.3.7

- Fix: Webcam-Livebild spielt jetzt korrekt ab auf Mobilgeräten (muted + explizites play())
- Fix: Auslöser-Button erst aktiv wenn Kamera-Feed bereit ist (kein schwarzes Bild mehr)
- Ladeindikator "Kamera wird gestartet..." während Webcam-Initialisierung
- Neuer i18n-Key camera.starting in allen 5 Sprachen

## 1.3.6

- Kamera-UI: Alle Texte vollständig in 5 Sprachen übersetzt (DE, EN, ES, FR, RU)
- Versionen über alle Komponenten synchronisiert (Frontend, Backend, Add-on)
- Changelog wird jetzt im Home Assistant Add-on angezeigt

## 1.3.5

- Kamera: „Take Photo" und „Use Webcam" Buttons werden jetzt immer angezeigt (Mobile)
- Kamera: Verbesserte Darstellung des Foto-Overlays auf dem Handy
- Kamera: Fallback auf Dateiauswahl, wenn getUserMedia nicht verfügbar ist

## 1.3.4

- Webcam-Zugriff auf dem Handy aktiviert
- Formular-Abschnitte klappen sich nach QR-Scan automatisch auf

## 1.3.3

- Kamera: Direkter Datei-Picker auf Mobilgeräten
- QR-Scanner: Erkannte Daten werden automatisch in die richtigen Felder eingetragen (Seriennummer, MAC-Adresse, etc.)

## 1.3.2

- Ingress-Stream für Kamera-/Mikrofon-Zugriff im iframe aktiviert

## 1.3.1

- Fix: Lizenz-Validierung (HMAC-Vergleich) funktioniert jetzt sowohl über HTTPS als auch HTTP

## 1.3.0

- Lizenz-System: Free (50 Geräte, Englisch) und Pro (unbegrenzt, 5 Sprachen, Kamera, Scanner, Export)
- Lizenzschlüssel wird serverseitig gespeichert
- QR-Code / Barcode-Scanner mit automatischer Feld-Befüllung
- Foto-Aufnahme mit Vorschau (Bestätigen/Erneut aufnehmen)
- 5 Sprachen: Deutsch, Englisch, Spanisch, Französisch, Russisch
- Excel-Export für alle Gerätedaten

## 1.2.0

- Kompatibilität mit HA Supervisor verbessert

## 1.1.2

- Add-on Version angepasst

## 1.1.1

- Fix: Nabu Casa Ingress API-Pfad-Erkennung korrigiert

## 1.1.0

- Kompatibilität mit HA-Updates verbessert
- Sidebar-Integration (Ingress)

## 1.0.0

- Erste Veröffentlichung als Home Assistant Add-on
- Geräte erfassen, bearbeiten, löschen (CRUD)
- Offline-Modus mit automatischer Synchronisation (IndexedDB)
- Dashboard mit Statistiken nach Typ und Standort
- Suche und Filter nach Gerätetyp
- Responsive Design für Handy und Desktop
