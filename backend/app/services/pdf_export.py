"""PDF export service for insurance documentation.

Generates a formatted PDF with device inventory including:
- Summary statistics
- Device table with selected fields
- Per-device detail pages (for insurance claims)

v2.5.3: accepts an optional ``fields`` list. When given, the summary table
and the detail pages render only those fields; column widths are derived
from a fixed-weight map. Prior versions ignored ``fields=`` entirely — the
frontend's ExportPicker looked broken because every export came out with
the same 8 table columns regardless of checkbox state.
"""

from __future__ import annotations

from datetime import datetime
from io import BytesIO

from fpdf import FPDF

from app.config import settings

# Testrunde 05.09.2026: Das PDF war durchgaengig englisch beschriftet, waehrend
# die Excel-Datei deutsch ist. Beide Dateien entstehen im selben Dialog aus
# denselben Daten -- das muss zusammenpassen. Die Beschriftung folgt jetzt der
# eingestellten Add-on-Sprache, Deutsch fuer "de", sonst Englisch.
FIELD_LABELS_EN: dict[str, str] = {
    "nr": "#",
    "typ": "Type",
    "bezeichnung": "Name",
    "modell": "Model",
    "hersteller": "Manufacturer",
    "standort_name": "Location",
    "standort_floor_id": "Floor",
    "standort_area_id": "Area ID",
    "seriennummer": "Serial No.",
    "ain_artikelnr": "Article No.",
    "firmware": "Firmware",
    "integration": "Integration",
    "netzwerk": "Network",
    "stromversorgung": "Power",
    "ip_adresse": "IP Address",
    "mac_adresse": "MAC Address",
    "anschaffungsdatum": "Purchased",
    "garantie_bis": "Warranty",
    "ha_device_id": "HA Device ID",
    "ha_entity_id": "HA Entity ID",
    "funktion": "Function",
    "anmerkungen": "Notes",
    # v3.0.0: handover documentation
    "external_url": "External Link",
    "ohne_ha": "Works without HA",
    "ohne_ha_hinweis": "Without-HA Note",
    # v3.1.0 (Roadmap Nr. 19)
    "schalter_gebrueckt": "Wall switch bridged",
    "schalter_gebrueckt_hinweis": "Switch note",
    # v3.2.0 (Forum #93)
    "inventarnummer": "Inventory No.",
    "sachgesamtheit": "Asset group",
    # v3.2.0 (Roadmap Nr. 26)
    "fest_verbaut": "Fixed install",
}

FIELD_LABELS_DE: dict[str, str] = {
    "nr": "Nr",
    "typ": "Typ",
    "bezeichnung": "Bezeichnung",
    "modell": "Modell",
    "hersteller": "Hersteller",
    "standort_name": "Standort",
    "standort_floor_id": "Etage",
    "standort_area_id": "Bereich-ID",
    "seriennummer": "Seriennummer",
    "ain_artikelnr": "AIN/Artikelnr.",
    "firmware": "Firmware",
    "integration": "Integration",
    "netzwerk": "Netzwerk",
    "stromversorgung": "Strom",
    "ip_adresse": "IP-Adresse",
    "mac_adresse": "MAC-Adresse",
    "anschaffungsdatum": "Gekauft am",
    "garantie_bis": "Garantie bis",
    "ha_device_id": "HA Device ID",
    "ha_entity_id": "HA Entity ID",
    "funktion": "Funktion",
    "anmerkungen": "Anmerkungen",
    "external_url": "Externer Link",
    "ohne_ha": "Ohne HA nutzbar",
    "ohne_ha_hinweis": "Hinweis ohne HA",
    "schalter_gebrueckt": "Schalter gebrückt",
    "schalter_gebrueckt_hinweis": "Hinweis Schalter",
    "inventarnummer": "Inv.-Nr.",
    "sachgesamtheit": "Sachgesamtheit",
    "fest_verbaut": "Fest verbaut",
}

# Felder, die sprachneutral als yes/no gespeichert werden.
YES_NO_FIELDS = {"ohne_ha", "schalter_gebrueckt", "sachgesamtheit", "fest_verbaut"}

# v3.0.0: stored language-neutrally as yes/no.
OHNE_HA_LABELS_EN: dict[str, str] = {"yes": "Yes", "no": "No"}
OHNE_HA_LABELS_DE: dict[str, str] = {"yes": "Ja", "no": "Nein"}


def _labels_for(language: str) -> tuple[dict[str, str], dict[str, str], str]:
    """(Feldbeschriftung, Ohne-HA-Werte, Dokumenttitel) fuer eine Sprache."""
    if (language or "").lower().startswith("de"):
        return FIELD_LABELS_DE, OHNE_HA_LABELS_DE, "Geräteübersicht"
    return FIELD_LABELS_EN, OHNE_HA_LABELS_EN, "Device Inventory"

# Column weight for the summary table (relative, normalised to usable width).
FIELD_WEIGHTS: dict[str, float] = {
    "nr": 1.0,
    "typ": 1.8,
    "bezeichnung": 5.0,
    "modell": 2.5,
    "hersteller": 1.8,
    "standort_name": 2.2,
    "standort_floor_id": 1.4,
    "standort_area_id": 2.0,
    "seriennummer": 2.0,
    "ain_artikelnr": 2.0,
    "firmware": 1.2,
    "integration": 2.0,
    "netzwerk": 1.4,
    "stromversorgung": 1.6,
    "ip_adresse": 1.6,
    "mac_adresse": 2.0,
    "anschaffungsdatum": 1.6,
    "garantie_bis": 1.6,
    "ha_device_id": 3.5,
    "ha_entity_id": 2.8,
    "funktion": 3.5,
    "anmerkungen": 3.5,
    "external_url": 3.5,
    "ohne_ha": 1.8,
    "ohne_ha_hinweis": 3.0,
    "schalter_gebrueckt": 1.8,
    "schalter_gebrueckt_hinweis": 3.0,
    "inventarnummer": 1.8,
    "sachgesamtheit": 1.8,
    "fest_verbaut": 1.5,
}

DEFAULT_FIELDS: list[str] = [
    "nr", "inventarnummer", "bezeichnung", "typ", "hersteller",
    "seriennummer", "standort_name",
    "anschaffungsdatum", "garantie_bis",
]

USABLE_WIDTH_MM = 190.0


class DevicePDF(FPDF):
    """Custom PDF with header/footer for device inventory."""

    def __init__(self, title: str = "Device Inventory", orientation: str = "P", page_word: str = "Page"):
        super().__init__(orientation=orientation)
        self._doc_title = title
        self._page_word = page_word
        self._timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 8, self._doc_title, align="L")
        self.set_font("Helvetica", "", 8)
        self.cell(0, 8, self._timestamp, align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(31, 78, 121)  # #1F4E79
        self.set_line_width(0.5)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150)
        self.cell(0, 10, f"{self._page_word} {self.page_no()}/{{nb}}", align="C")


def _compute_col_widths(fields: list[str], usable_width_mm: float = USABLE_WIDTH_MM) -> list[float]:
    weights = [FIELD_WEIGHTS.get(f, 2.0) for f in fields]
    total = sum(weights) or 1.0
    return [usable_width_mm * w / total for w in weights]



def _widen_number_column(
    pdf: FPDF, fields: list[str], col_widths: list[float], device_count: int
) -> list[float]:
    """Der Nr-Spalte so viel Platz geben, wie die groesste Nummer braucht.

    Die laufende Nummer wird bewusst nie gekuerzt -- aus "100" wurde sonst
    "10." und die Liste war als Referenz wertlos (Testrunde 05.09.2026). Ohne
    diese Anpassung wuerde sie ab einer bestimmten Geraetezahl stattdessen in
    die Nachbarspalte laufen. Der Mehrbedarf wird den uebrigen Spalten
    anteilig abgezogen.
    """
    if "nr" not in fields or device_count <= 0:
        return col_widths

    i_nr = fields.index("nr")
    pdf.set_font("Helvetica", "", 7)
    needed = pdf.get_string_width(str(device_count)) + 2.0
    missing = needed - col_widths[i_nr]
    if missing <= 0:
        return col_widths

    rest = sum(w for i, w in enumerate(col_widths) if i != i_nr) or 1.0
    return [
        needed if i == i_nr else w - missing * (w / rest)
        for i, w in enumerate(col_widths)
    ]


# Mehr als das bekommt die Inventarnummer-Spalte nicht -- eine einzelne
# ueberlange Nummer soll nicht die halbe Tabelle verdraengen.
MAX_INVENTARNUMMER_WIDTH_MM = 30.0


def _widen_inventarnummer_column(
    pdf: FPDF, fields: list[str], col_widths: list[float], devices: list[dict]
) -> list[float]:
    """Der Inventarnummer-Spalte den Platz der laengsten Nummer geben.

    Die Nummer ist eine Kennung: "EDV-2024-00." findet am Aufkleber niemand
    wieder. Deshalb bekommt die Spalte, was die laengste Nummer braucht (bis
    MAX_INVENTARNUMMER_WIDTH_MM); der Mehrbedarf wird den uebrigen Spalten
    anteilig abgezogen -- die Nr-Spalte bleibt unangetastet.
    """
    if "inventarnummer" not in fields:
        return col_widths

    i_inv = fields.index("inventarnummer")
    pdf.set_font("Helvetica", "", 7)
    longest = max(
        (pdf.get_string_width(_safe_text(str(d.get("inventarnummer") or ""))) for d in devices),
        default=0.0,
    )
    needed = min(longest + 2.0, MAX_INVENTARNUMMER_WIDTH_MM)
    missing = needed - col_widths[i_inv]
    if missing <= 0:
        return col_widths

    fixed = {i_inv} | ({fields.index("nr")} if "nr" in fields else set())
    rest = sum(w for i, w in enumerate(col_widths) if i not in fixed) or 1.0
    return [
        needed if i == i_inv else (w if i in fixed else w - missing * (w / rest))
        for i, w in enumerate(col_widths)
    ]


def _drop_empty_inventarnummer(selected: list[str], devices: list[dict]) -> list[str]:
    """v3.2.0: Die Inventarnummer gehoert zu jeder Vorlage. Traegt aber kein
    Geraet eine, waere das eine leere Spalte, die den uebrigen die Breite
    nimmt -- dann faellt sie im PDF weg (Tabelle und Detailseiten). Excel
    behaelt die Spalte: dort traegt man die Nummern ein und liest sie wieder ein.
    """
    if "inventarnummer" not in selected or len(selected) == 1:
        return selected
    if any(str(d.get("inventarnummer") or "").strip() for d in devices):
        return selected
    return [f for f in selected if f != "inventarnummer"]


def export_devices_to_pdf(
    devices: list[dict],
    fields: list[str] | None = None,
    detail_pages: bool = True,
    language: str | None = None,
    image_refs: dict | None = None,
    images: list | None = None,
) -> bytes:
    """Generate a PDF document from device list.

    When ``fields`` is provided, the summary table renders exactly those
    columns (auto-widthed) and the detail pages show the same fields as
    label/value pairs. When None, the classic 8-column summary + 14-field
    detail layout is preserved.

    ``detail_pages=False`` gives the summary table only. Die Vorlage
    "Rueckbau/Elektriker" nutzt das: Eine Liste fuer den Handwerker soll auf
    ein paar Blatt passen, nicht auf 61 Seiten (Testrunde 05.09.2026).
    """
    field_labels, ohne_ha_labels, doc_title = _labels_for(
        language if language is not None else settings.LANGUAGE
    )

    selected = [f for f in (fields or DEFAULT_FIELDS) if f in field_labels]
    if not selected:
        selected = DEFAULT_FIELDS
    selected = _drop_empty_inventarnummer(selected, devices)
    # v3.1.0 (GitHub #26): Verweisspalte auf den Bildanhang.
    image_refs = image_refs or {}
    images = images or []
    de = field_labels is FIELD_LABELS_DE
    if images:
        field_labels = {**field_labels, IMAGE_REF_FIELD: "Bilder" if de else "Images"}
        selected = [*selected, IMAGE_REF_FIELD]

    # Testrunde 05.09.2026: Mit 15 Spalten blieben auf A4 hochkant rund 12 mm
    # je Spalte -- Koepfe ueberlappten, Werte waren auf sechs Zeichen gekuerzt
    # ("PC-10-F6.", "FRITZ."). Ab neun Spalten deshalb Querformat.
    landscape = len(selected) > 8

    pdf = DevicePDF(title=doc_title, orientation="L" if landscape else "P",
                    page_word="Seite" if de else "Page")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # --- Summary ---
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(31, 78, 121)
    pdf.cell(0, 8, "Übersicht" if de else "Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0)
    pdf.set_font("Helvetica", "", 10)

    total = len(devices)
    types = len(set(d.get("typ", "") for d in devices))
    locations = len(set(d.get("standort_name", "") for d in devices if d.get("standort_name")))
    manufacturers = len(set(d.get("hersteller", "") for d in devices if d.get("hersteller")))

    pdf.cell(50, 6, f"{'Geräte gesamt' if de else 'Total devices'}: {total}")
    pdf.cell(50, 6, f"{'Typen' if de else 'Types'}: {types}")
    pdf.cell(50, 6, f"{'Standorte' if de else 'Locations'}: {locations}")
    pdf.cell(0, 6, f"{'Hersteller' if de else 'Manufacturers'}: {manufacturers}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # --- Device Table ---
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(31, 78, 121)
    pdf.cell(0, 8, "Geräteliste" if de else "Device List", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0)

    usable = pdf.w - pdf.l_margin - pdf.r_margin
    col_widths = _compute_col_widths(selected, usable)

    col_widths = _widen_number_column(pdf, selected, col_widths, len(devices))
    col_widths = _widen_inventarnummer_column(pdf, selected, col_widths, devices)
    headers = [field_labels[f] for f in selected]
    # Per-column truncation proportional to column width (~2mm per char).
    # Kopfzeile kleiner setzen als die Daten, damit lange Beschriftungen
    # ("Hinweis ohne HA") ohne Kuerzung in die Spalte passen.
    pdf.set_font("Helvetica", "B", 6)
    # v3.2.0: Beschriftungen aus zwei Woertern ("Fest verbaut", "Schalter
    # gebrueckt") brechen in schmalen Spalten auf zwei Zeilen um, statt als
    # "Schalter ." abgeschnitten zu werden.
    headers = [_wrap_header(pdf, h, w) for h, w in zip(headers, col_widths)]
    header_h = 7.0 if any(len(h) > 1 for h in headers) else 6.0

    def _draw_header() -> None:
        pdf.set_font("Helvetica", "B", 6)
        pdf.set_fill_color(31, 78, 121)
        pdf.set_text_color(255)
        y = pdf.get_y()
        for i, lines in enumerate(headers):
            x = pdf.get_x()
            pdf.cell(col_widths[i], header_h, "" if len(lines) > 1 else lines[0],
                     border=1, fill=True, align="C")
            if len(lines) > 1:
                for k, line in enumerate(lines):
                    pdf.set_xy(x, y + 0.9 + k * 2.6)
                    pdf.cell(col_widths[i], 2.6, line, align="C")
                pdf.set_xy(x + col_widths[i], y)
        pdf.ln(header_h)

    _draw_header()

    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(0)
    fill = False

    for idx, device in enumerate(devices, 1):
        # v3.1.0: an der Seitenhoehe messen. Die feste 265 griff im Querformat
        # (210 mm) nie -- fpdf brach selbst um, und ab Seite 2 fehlte der
        # Tabellenkopf.
        if pdf.get_y() > pdf.h - 32:
            pdf.add_page()
            _draw_header()
            pdf.set_font("Helvetica", "", 7)
            pdf.set_text_color(0)
            fill = False

        pdf.set_fill_color(240, 245, 250) if fill else pdf.set_fill_color(255)

        for i, f in enumerate(selected):
            if f == "nr":
                val = str(idx)
            elif f in YES_NO_FIELDS:
                val = ohne_ha_labels.get(str(device.get(f) or ""), "")
            elif f == IMAGE_REF_FIELD:
                val = ", ".join(image_refs.get(device.get("id"), []))
            else:
                val = str(device.get(f, "") or "")
            align = "C" if f == "nr" else "L"
            # Die laufende Nummer wird nie gekuerzt -- aus "100" wurde sonst
            # "10." und die Liste war nicht mehr referenzierbar
            # (Testrunde 05.09.2026).
            text = val if f == "nr" else _fit(pdf, val, col_widths[i])
            pdf.cell(col_widths[i], 5, text, border=1, fill=True, align=align)
        pdf.ln()
        fill = not fill

    # --- Detail pages ---
    if devices and detail_pages:
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(31, 78, 121)
        pdf.cell(0, 8, "Gerätedetails" if de else "Device Details", new_x="LMARGIN", new_y="NEXT")

        # Detail pages show the selected fields as label/value rows. "nr"
        # and "bezeichnung" are surfaced in the heading, so skip them below.
        detail_fields = [f for f in selected if f not in ("nr", "bezeichnung", "anmerkungen")]

        for idx, device in enumerate(devices, 1):
            if pdf.get_y() > 240:
                pdf.add_page()

            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(31, 78, 121)
            pdf.cell(
                0, 7,
                f"{idx}. {_safe_text(device.get('bezeichnung', 'Unknown'))}",
                new_x="LMARGIN", new_y="NEXT",
            )

            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(0)

            for f in detail_fields:
                value = device.get(f, "")
                if f == IMAGE_REF_FIELD:
                    value = ", ".join(image_refs.get(device.get("id"), []))
                if f in YES_NO_FIELDS:
                    value = ohne_ha_labels.get(str(value or ""), "")
                if not value:
                    continue
                pdf.set_font("Helvetica", "B", 8)
                pdf.cell(30, 5, f"{field_labels.get(f, f)}:")
                pdf.set_font("Helvetica", "", 8)
                pdf.cell(0, 5, _safe_text(str(value)), new_x="LMARGIN", new_y="NEXT")

            # Notes get a multi_cell if they were selected.
            #
            # v2.6.0: Forum report — at ~3000 characters the layout
            # broke because fpdf2's auto_page_break interacts badly with the
            # custom header() when a multi_cell straddles a page boundary,
            # producing a header that overlaps the continuing notes block.
            # We cap the PDF rendering at NOTES_PDF_MAX_LEN and point users
            # to the Excel export for the full text. Excel handles arbitrary
            # cell length without layout damage.
            if "anmerkungen" in selected and device.get("anmerkungen"):
                NOTES_PDF_MAX_LEN = 1000
                full_notes = _safe_text(str(device["anmerkungen"]))
                truncated = len(full_notes) > NOTES_PDF_MAX_LEN
                shown = (
                    full_notes[:NOTES_PDF_MAX_LEN].rsplit(" ", 1)[0] + "..."
                    if truncated else full_notes
                )

                # If we're already deep on the page, force a fresh one before
                # rendering the notes block — keeps the "Notes:" label and
                # at least the first lines together.
                if pdf.get_y() > 240:
                    pdf.add_page()

                pdf.set_font("Helvetica", "B", 8)
                pdf.cell(30, 5, "Anmerkungen:" if de else "Notes:")
                pdf.set_font("Helvetica", "", 8)
                pdf.multi_cell(0, 5, shown)

                if truncated:
                    pdf.set_font("Helvetica", "I", 7)
                    pdf.set_text_color(120)
                    pdf.cell(
                        0, 4,
                        f"... ({len(full_notes)} chars total — full text in Excel export)",
                        new_x="LMARGIN", new_y="NEXT",
                    )
                    pdf.set_text_color(0)

            pdf.ln(3)
            pdf.set_draw_color(200)
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(2)

    if images:
        _render_image_appendix(pdf, images, de)

    buf = BytesIO()
    pdf.output(buf)
    return buf.getvalue()


IMAGE_REF_FIELD = "_bilder"


def _render_image_appendix(pdf: FPDF, images: list, de: bool) -> None:
    """GitHub #26: jedes Bild einmal, mit Marke, Beschriftung und Geraeten."""
    from app.services.export_images import load_for_pdf

    usable_w = pdf.w - pdf.l_margin - pdf.r_margin
    max_h = (pdf.h - 20 - 30) / 2 - 14  # zwei Bilder je Seite
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(31, 78, 121)
    pdf.cell(0, 8, "Bildanhang" if de else "Image appendix", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0)

    for img in images:
        pil = load_for_pdf(img.path)
        if pil is None:
            continue
        w_px, h_px = pil.size
        w = usable_w
        h = w * h_px / w_px
        if h > max_h:
            h = max_h
            w = h * w_px / h_px
        if pdf.get_y() + h + 14 > pdf.h - 20:
            pdf.add_page()
        pdf.set_font("Helvetica", "B", 9)
        title = img.label
        if img.caption:
            title += f" - {img.caption}"
        pdf.cell(0, 5, _fit(pdf, title, usable_w), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 7)
        prefix = "Gehört zu: " if de else "Belongs to: "
        pdf.cell(0, 4, _fit(pdf, prefix + ", ".join(img.devices), usable_w), new_x="LMARGIN", new_y="NEXT")
        pdf.image(pil, x=pdf.l_margin, y=pdf.get_y() + 1, w=w, h=h)
        pdf.set_y(pdf.get_y() + h + 5)


def _safe_text(text: str) -> str:
    """Remove characters not supported by Latin-1 (e.g. emojis)."""
    return "".join(c for c in text if ord(c) < 256)


def _wrap_header(pdf: FPDF, label: str, width_mm: float) -> list[str]:
    """Spaltenkopf als eine Zeile, wenn er passt, sonst an einem Leerzeichen
    auf zwei Zeilen verteilt. Erst was dann noch zu lang ist, wird gekuerzt."""
    label = _safe_text(label or "")
    usable = width_mm - 1.6
    if pdf.get_string_width(label) <= usable or " " not in label:
        return [_fit(pdf, label, width_mm)]
    words = label.split(" ")
    # Den Umbruch waehlen, bei dem die laengere Zeile am kuerzesten ist.
    best = min(
        range(1, len(words)),
        key=lambda k: max(pdf.get_string_width(" ".join(words[:k])),
                          pdf.get_string_width(" ".join(words[k:]))),
    )
    return [_fit(pdf, " ".join(words[:best]), width_mm), _fit(pdf, " ".join(words[best:]), width_mm)]


def _fit(pdf: FPDF, text: str, width_mm: float) -> str:
    """Text auf die Spaltenbreite kuerzen -- gemessen, nicht geschaetzt.

    Vorher wurde mit rund 2 mm je Zeichen gerechnet. Bei 7 pt Helvetica ist
    ein Zeichen im Schnitt aber nur etwa 1,4 mm breit, deshalb wurden Namen
    abgeschnitten, obwohl die Spalte noch Platz hatte (Testrunde 05.09.2026).
    """
    text = _safe_text(text or "")
    if not text:
        return ""
    usable = width_mm - 1.6  # Zellenrand
    if pdf.get_string_width(text) <= usable:
        return text
    while text and pdf.get_string_width(text + ".") > usable:
        text = text[:-1]
    return (text + ".") if text else ""


def _truncate(text: str, max_len: int) -> str:
    if not text:
        return ""
    text = _safe_text(text)
    if len(text) <= max_len:
        return text
    return text[:max_len - 1] + "."
