"""Laesst den CI-Lauf scheitern, wenn pytest nichts ausgefuehrt oder etwas uebersprungen hat.

Hintergrund: bis 13.12.2026 lief im Workflow "Tests" kein einziger Backend-Test,
und lokal fiel eine ganze Testdatei stillschweigend weg, weil ein Paket fehlte.
"""
import sys
import xml.etree.ElementTree as ET

root = ET.parse(sys.argv[1]).getroot()
suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
tests = sum(int(s.get("tests", 0)) for s in suites)
skipped = sum(int(s.get("skipped", 0)) for s in suites)
print(f"{tests} Tests ausgefuehrt, {skipped} uebersprungen")
if tests == 0:
    sys.exit("Keine Tests gefunden")
if skipped:
    sys.exit("Tests uebersprungen - fehlt ein Paket aus requirements-dev.txt?")
