"""Regressionstests zur Testrunde v3.0.0-preview.1 (05.09.2026).

* T8 -- der Excel-Export hat Geraete dupliziert: 478 Zeilen fuer 314 Geraete.
  Ursache war ein beidseitiger Substring-Vergleich in ``_categorize_devices``,
  durch den ``"fritz"`` auch auf die Kategorie ``"fritz (device_tracker)"``
  passte und jedes FRITZ!Box-Geraet in zwei Kategorien landete.
* T5 -- ``external_url`` gehoert in die Vorlagen "Rueckbau" und "Nachlass",
  die Ohne-HA-Felder zusaetzlich in "Nachlass".
* T9 -- der PDF-Export muss sich ohne Detailseiten erzeugen lassen.
"""

from app.routers.export import EXPORT_FIELD_PRESETS
from app.services.excel_export import _categorize_devices, _integration_matches
from app.services.pdf_export import export_devices_to_pdf


def _dev(device_id: int, integration: str) -> dict:
    return {"id": device_id, "integration": integration, "bezeichnung": f"Geraet {device_id}"}


def test_each_device_lands_in_exactly_one_category():
    devices = [
        _dev(1, "fritz"),
        _dev(2, "fritz"),
        _dev(3, "zigbee2mqtt"),
        _dev(4, "alexa_devices"),
        _dev(5, "voellig_unbekannt"),
    ]
    grouped = _categorize_devices(devices)

    exported_ids = [d["id"] for _, cat_devices in grouped for d in cat_devices]
    assert sorted(exported_ids) == [1, 2, 3, 4, 5]
    assert len(exported_ids) == len(set(exported_ids)), "Geraet mehrfach exportiert"


def test_short_integration_does_not_match_longer_category_pattern():
    # Der alte Fehler: "fritz" ist Substring von "fritz (device_tracker)".
    assert _integration_matches("fritz", ["fritz"]) is True
    assert _integration_matches("fritz", ["fritz (device_tracker)"]) is False
    assert _integration_matches("fritz (device_tracker)", ["fritz"]) is False


def test_comma_separated_integration_still_matches():
    assert _integration_matches("fritz, fritzbox", ["fritz"]) is True
    assert _integration_matches("fritz, fritzbox", ["fritzbox"]) is True


def test_unknown_integration_goes_to_sonstige():
    grouped = dict(_categorize_devices([_dev(1, "gibtsnicht")]))
    assert "Sonstige Geraete" in grouped


def test_rueckbau_preset_carries_external_link_but_no_purchase_data():
    fields = EXPORT_FIELD_PRESETS["rueckbau"]
    assert "external_url" in fields
    assert "ohne_ha" in fields and "ohne_ha_hinweis" in fields
    assert "seriennummer" not in fields
    assert "anschaffungsdatum" not in fields


def test_nachlass_preset_carries_handover_fields():
    fields = EXPORT_FIELD_PRESETS["nachlass"]
    assert "external_url" in fields
    assert "ohne_ha" in fields and "ohne_ha_hinweis" in fields
    assert "seriennummer" in fields
    # Netzwerkdetails interessieren einen Erben nicht.
    for noise in ("mac_adresse", "ip_adresse", "firmware", "integration", "netzwerk"):
        assert noise not in fields


def test_rueckbau_preset_has_no_ha_internals():
    assert "integration" not in EXPORT_FIELD_PRESETS["rueckbau"]


def test_versicherung_preset_links_to_the_invoice():
    fields = EXPORT_FIELD_PRESETS["versicherung"]
    assert "external_url" in fields
    assert "seriennummer" in fields and "anschaffungsdatum" in fields
    assert "netzwerk" not in fields


def test_every_preset_carries_inventarnummer_right_after_nr():
    """14.12.2026 (Matthias): die Inventarnummer gehoert in ALLE Vorlagen,
    nicht nur in die Versicherungsliste."""
    assert set(EXPORT_FIELD_PRESETS) == {"versicherung", "rueckbau", "notfallmappe", "nachlass"}
    for name, fields in EXPORT_FIELD_PRESETS.items():
        assert fields.index("inventarnummer") == fields.index("nr") + 1, name


def test_default_exports_carry_inventarnummer():
    from app.services import excel_export, pdf_export

    for module in (excel_export, pdf_export):
        fields = module.DEFAULT_FIELDS
        assert fields.index("inventarnummer") == fields.index("nr") + 1, module.__name__


def test_pdf_always_shows_the_inventarnummer_column(monkeypatch):
    """Matthias 14.12.2026: "immer anzeigen" -- die Spalte steht auch dann im
    PDF, wenn noch kein Geraet eine Inventarnummer traegt."""
    import app.services.pdf_export as pdf_export

    seen: list[list[str]] = []
    original = pdf_export._compute_col_widths

    def spy(fields, usable_width_mm=pdf_export.USABLE_WIDTH_MM):
        seen.append(list(fields))
        return original(fields, usable_width_mm)

    monkeypatch.setattr(pdf_export, "_compute_col_widths", spy)

    fields = EXPORT_FIELD_PRESETS["rueckbau"]
    ohne = [{"bezeichnung": "A"}, {"bezeichnung": "B", "inventarnummer": "  "}]
    mit = ohne + [{"bezeichnung": "C", "inventarnummer": "0001"}]
    for rows in (ohne, mit):
        assert export_devices_to_pdf(rows, fields=fields, detail_pages=False)[:5] == b"%PDF-"
    assert len(seen) == 2
    for columns in seen:
        assert columns == fields
        assert columns.index("inventarnummer") == columns.index("nr") + 1


def test_pdf_never_truncates_a_normal_inventarnummer():
    """Eine gekuerzte Kennung ist wertlos -- die Spalte waechst mit der
    laengsten Nummer (bis zur Obergrenze), die Gesamtbreite bleibt gleich."""
    from fpdf import FPDF
    from app.services.pdf_export import (
        MAX_INVENTARNUMMER_WIDTH_MM, _compute_col_widths, _fit, _widen_inventarnummer_column,
    )

    fields = EXPORT_FIELD_PRESETS["nachlass"]  # die breiteste Vorlage
    pdf = FPDF(orientation="L")
    pdf.add_page()
    usable = pdf.w - pdf.l_margin - pdf.r_margin
    base = _compute_col_widths(fields, usable)
    i = fields.index("inventarnummer")

    devices = [{"inventarnummer": "0001"}, {"inventarnummer": "EDV-2024-00017"}, {}]
    widths = _widen_inventarnummer_column(pdf, fields, list(base), devices)
    pdf.set_font("Helvetica", "", 7)
    assert _fit(pdf, "EDV-2024-00017", widths[i]) == "EDV-2024-00017"
    assert _fit(pdf, "EDV-2024-00017", base[i]) != "EDV-2024-00017"  # ohne Anpassung gekuerzt
    assert abs(sum(widths) - sum(base)) < 0.01
    assert widths[fields.index("nr")] == base[fields.index("nr")]
    assert all(w > 0 for w in widths)

    # Kurze Nummern: nichts aendert sich.
    assert _widen_inventarnummer_column(pdf, fields, list(base), [{"inventarnummer": "1"}]) == base
    # Obergrenze: eine ueberlange Nummer verdraengt nicht die Tabelle.
    lang = _widen_inventarnummer_column(pdf, fields, list(base), [{"inventarnummer": "X" * 80}])
    assert abs(lang[i] - MAX_INVENTARNUMMER_WIDTH_MM) < 0.01


def test_excel_keeps_the_empty_inventarnummer_column():
    """Excel ist die Liste zum Ausfuellen und Wiedereinlesen -- die Spalte
    bleibt auch leer stehen."""
    import io as _io
    from openpyxl import load_workbook
    from app.services.excel_export import export_devices_to_xlsx

    data = export_devices_to_xlsx(
        [{"nr": 1, "bezeichnung": "A", "typ": "Sensor"}],
        fields=EXPORT_FIELD_PRESETS["rueckbau"], flat=True,
    )
    ws = load_workbook(_io.BytesIO(data)).worksheets[0]
    assert [c.value for c in ws[1]][:2] == ["Nr", "Inventarnummer"]


def test_pdf_without_detail_pages_is_smaller():
    devices = [
        {"id": i, "nr": i, "bezeichnung": f"Geraet {i}", "typ": "Sensor",
         "hersteller": "ACME", "modell": "X", "integration": "fritz"}
        for i in range(1, 40)
    ]
    fields = EXPORT_FIELD_PRESETS["rueckbau"]
    with_details = export_devices_to_pdf(devices, fields=fields, detail_pages=True)
    without_details = export_devices_to_pdf(devices, fields=fields, detail_pages=False)
    assert len(without_details) < len(with_details)


def test_bosch_and_tuya_land_in_their_own_category():
    """Die DB schreibt "bosch_shc" und "tuya"; gesucht wurde nach "boschshc"
    bzw. nur "localtuya" — beides traf nie, die Geraete fielen unter
    "Sonstige Geraete" (Testrunde 05.09.2026: 22 Bosch-Geraete)."""
    grouped = dict(_categorize_devices([_dev(1, "bosch_shc"), _dev(2, "tuya"), _dev(3, "localtuya")]))
    assert [d["id"] for d in grouped["Bosch Smart Home (SHC)"]] == [1]
    assert sorted(d["id"] for d in grouped["Tuya (LocalTuya)"]) == [2, 3]
    assert "Sonstige Geraete" not in grouped


def test_ha_version_uses_a_leading_slash_and_does_not_cache_failures(monkeypatch):
    """Zwei Fehler aus dem ersten Anlauf am 05.09.2026: der Pfad wurde ohne
    fuehrenden Schraegstrich an eine auf ``/api`` endende Basis gehaengt
    (``/apiconfig`` statt ``/api/config``), und ein Fehlversuch wurde als ""
    gecacht -- danach blieb das Feld dauerhaft leer."""
    import asyncio
    from app.services import ha_client

    ha_client._ha_version_cache = None
    calls: list[str] = []

    async def failing_ws(cmd):
        raise RuntimeError("WebSocket nicht erreichbar")

    monkeypatch.setattr(ha_client, "_ws_command", failing_ws)

    async def failing_get(path):
        calls.append(path)
        raise RuntimeError("HA nicht erreichbar")

    monkeypatch.setattr(ha_client, "_get", failing_get)
    assert asyncio.run(ha_client.get_ha_version()) == ""
    assert calls == ["/config"], "Pfad muss mit / beginnen"

    async def working_get(path):
        calls.append(path)
        return {"version": "2026.8.3"}

    monkeypatch.setattr(ha_client, "_get", working_get)
    # Der Fehlversuch darf nicht gecacht worden sein.
    assert asyncio.run(ha_client.get_ha_version()) == "2026.8.3"
    ha_client._ha_version_cache = None


def test_ha_version_prefers_websocket_over_rest(monkeypatch):
    """Roadmap Nr. 18: der WebSocket ist der erste Weg; REST wird dann gar
    nicht mehr gefragt."""
    import asyncio
    from app.services import ha_client

    ha_client._ha_version_cache = None
    sent: list[dict] = []

    async def ws(cmd):
        sent.append(cmd)
        return {"version": "2026.10.0"}

    async def rest_must_not_run(path):
        raise AssertionError("REST darf nicht gefragt werden")

    monkeypatch.setattr(ha_client, "_ws_command", ws)
    monkeypatch.setattr(ha_client, "_get", rest_must_not_run)
    assert asyncio.run(ha_client.get_ha_version()) == "2026.10.0"
    assert sent == [{"type": "get_config"}]
    ha_client._ha_version_cache = None


def test_ha_version_cache_expires_after_an_ha_update(monkeypatch):
    """Roadmap Nr. 18: 3.0.0 meldete nach einem HA-Update bis zum
    Add-on-Neustart die alte Version (2026.9.0 statt 2026.9.2)."""
    import asyncio
    from app.services import ha_client

    ha_client._ha_version_cache = None
    now = [1000.0]
    monkeypatch.setattr(ha_client.time, "monotonic", lambda: now[0])
    current = ["2026.9.0"]

    async def ws(cmd):
        return {"version": current[0]}

    monkeypatch.setattr(ha_client, "_ws_command", ws)
    assert asyncio.run(ha_client.get_ha_version()) == "2026.9.0"
    current[0] = "2026.9.2"
    now[0] += 60
    assert asyncio.run(ha_client.get_ha_version()) == "2026.9.0", "innerhalb der Stunde gemerkt"
    now[0] += ha_client._HA_VERSION_TTL
    assert asyncio.run(ha_client.get_ha_version()) == "2026.9.2"
    ha_client._ha_version_cache = None


def _ent(entity_id: str, device_class: str | None = None) -> dict:
    return {"entity_id": entity_id, "original_device_class": device_class}


def test_power_source_needs_a_battery_entity():
    """Roadmap Nr. 17: ohne Beleg bleibt das Feld leer, statt "230V" zu raten."""
    from app.services.ha_import import _guess_power_source

    assert _guess_power_source([_ent("switch.steckdose"), _ent("sensor.power", "power")], "shelly") is None
    assert _guess_power_source([], None) is None


def test_power_source_battery_vs_rechargeable():
    from app.services.ha_import import _guess_power_source

    sensor = [_ent("binary_sensor.fenster", "window"), _ent("sensor.fenster_battery", "battery")]
    assert _guess_power_source(sensor, "zha") == "Batterie"
    charging = sensor + [_ent("binary_sensor.laedt", "battery_charging")]
    assert _guess_power_source(charging, "zha") == "Akku"
    mower = [_ent("lawn_mower.landroid"), _ent("sensor.landroid_battery", "battery")]
    assert _guess_power_source(mower, "landroid_cloud") == "Akku"
    phone = [_ent("sensor.handy_battery_level", "battery")]
    assert _guess_power_source(phone, "mobile_app") == "Akku"
    # Vom Nutzer ueberschriebene device_class zaehlt ebenso.
    assert _guess_power_source([{"entity_id": "sensor.x", "device_class": "Battery"}], None) == "Batterie"


def test_rueckbau_field_set_skips_detail_pages_without_an_explicit_flag(monkeypatch, tmp_path):
    """Die Oberflaeche vergass die aktive Vorlage beim Neuoeffnen des Dialogs,
    das PDF hatte deshalb wieder 61 Seiten. Der Server entscheidet jetzt auch
    ohne Flag anhand der Feldliste (Testrunde 05.09.2026)."""
    from fastapi.testclient import TestClient
    from app.config import settings
    from app.database import init_db
    from app.main import app
    import app.routers.export as export_module

    # Eigene leere Datenbank: ohne das las der Test die Entwickler-DB unter
    # backend/data/ und scheiterte ueberall, wo es den Ordner nicht gibt (CI).
    monkeypatch.setattr(settings, "DB_PATH", tmp_path / "test.db")
    init_db()

    seen: dict = {}

    def fake_pdf(rows, fields=None, detail_pages=True):
        seen["detail_pages"] = detail_pages
        return b"%PDF-1.4 fake"

    monkeypatch.setattr(export_module, "export_devices_to_pdf", fake_pdf)
    client = TestClient(app)

    rueckbau = ",".join(EXPORT_FIELD_PRESETS["rueckbau"])
    assert client.get(f"/api/export/pdf?fields={rueckbau}").status_code == 200
    assert seen["detail_pages"] is False

    nachlass = ",".join(EXPORT_FIELD_PRESETS["nachlass"])
    assert client.get(f"/api/export/pdf?fields={nachlass}").status_code == 200
    assert seen["detail_pages"] is False

    # Freie Auswahl: Detailseiten bleiben.
    assert client.get("/api/export/pdf?fields=nr,bezeichnung").status_code == 200
    assert seen["detail_pages"] is True

    # Ein explizites Flag schlaegt die Automatik.
    assert client.get(f"/api/export/pdf?fields={rueckbau}&details=true").status_code == 200
    assert seen["detail_pages"] is True


def test_running_number_is_never_truncated():
    """Ab 100 wurde die laufende Nummer gekuerzt ("10." statt "100"), weil die
    Nr-Spalte die schmalste ist und derselben Kuerzung unterlag wie Text
    (Testrunde 05.09.2026)."""
    from fpdf import FPDF
    from app.services.pdf_export import _compute_col_widths, _fit, _widen_number_column

    fields = EXPORT_FIELD_PRESETS["rueckbau"]
    pdf = FPDF(orientation="L")
    pdf.add_page()
    pdf.set_font("Helvetica", "", 7)
    widths = _compute_col_widths(fields, pdf.w - pdf.l_margin - pdf.r_margin)
    # Wie der Export selbst: Seit 3.2.0 hat die Vorlage 17 Spalten ("fest
    # verbaut" kam dazu), die Grundbreite allein reicht fuer vier Stellen
    # nicht mehr -- die Nr-Spalte wird an die Geraetezahl angepasst.
    widths = _widen_number_column(pdf, fields, widths, 1000)
    nr_width = widths[fields.index("nr")]

    # Vierstellig muss in die Spalte passen, ohne dass gekuerzt werden muss.
    assert _fit(pdf, "1000", nr_width) == "1000"


def test_number_column_grows_with_the_device_count():
    """Die Nr-Spalte muss auch fuenfstellige Nummern tragen. Da die laufende
    Nummer nie gekuerzt wird, wuerde sie sonst in die Nachbarspalte laufen.

    Geprueft wird die Breitenrechnung, nicht das gerenderte Dokument -- 99999
    Geraete tatsaechlich zu setzen dauert ueber eine Minute.
    """
    from fpdf import FPDF
    from app.services.pdf_export import _compute_col_widths

    fields = EXPORT_FIELD_PRESETS["nachlass"]
    pdf = FPDF(orientation="L")
    pdf.add_page()
    pdf.set_font("Helvetica", "", 7)
    base = _compute_col_widths(fields, pdf.w - pdf.l_margin - pdf.r_margin)[fields.index("nr")]

    # Bei 314 Geraeten reicht die Grundbreite, bei 99999 nicht mehr -- dann
    # muss verbreitert werden, sonst laeuft die Zahl ueber.
    assert pdf.get_string_width("314") + 2.0 <= base
    assert pdf.get_string_width("99999") + 2.0 > base


def test_number_column_fits_every_magnitude():
    """Eine Zeile je Groessenordnung: 1, 10, 100, 1000, 10000. Die laufende
    Nummer wird nie gekuerzt, also muss die Spalte jede davon vollstaendig
    tragen -- notfalls indem sie verbreitert wird."""
    from fpdf import FPDF
    from app.services.pdf_export import _compute_col_widths, _widen_number_column

    fields = EXPORT_FIELD_PRESETS["nachlass"]  # die breiteste Vorlage
    pdf = FPDF(orientation="L")
    pdf.add_page()
    pdf.set_font("Helvetica", "", 7)
    usable = pdf.w - pdf.l_margin - pdf.r_margin
    i_nr = fields.index("nr")

    for count in (1, 10, 100, 1000, 10000):
        widths = _widen_number_column(
            pdf, fields, _compute_col_widths(fields, usable), count
        )
        assert pdf.get_string_width(str(count)) <= widths[i_nr] - 1.5, (
            f"{count} passt nicht in die Nr-Spalte"
        )
        assert abs(sum(widths) - usable) < 0.5, "Gesamtbreite verschoben"


def test_widening_is_a_no_op_when_the_column_is_already_wide_enough():
    from fpdf import FPDF
    from app.services.pdf_export import _compute_col_widths, _widen_number_column

    fields = EXPORT_FIELD_PRESETS["rueckbau"]
    pdf = FPDF(orientation="L")
    pdf.add_page()
    pdf.set_font("Helvetica", "", 7)
    base = _compute_col_widths(fields, pdf.w - pdf.l_margin - pdf.r_margin)
    assert _widen_number_column(pdf, fields, list(base), 314) == base

