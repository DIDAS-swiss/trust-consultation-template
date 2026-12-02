"""User Stories der Trägerorganisation (US-01 bis US-08) und Abnahmekriterien AK-1, AK-2."""

import pathlib
import shutil
import unittest

import werkzeug as w


class Traeger(unittest.TestCase):
    def setUp(self):
        self.u = w.Umgebung()

    def tearDown(self):
        self.u.aufraeumen()

    def test_US01_instanz_nur_mit_konfiguration(self):
        """AK-1: Eine aus der Vorlage erzeugte Instanz veröffentlicht die Website ohne Änderung am Code."""
        self.u.anwenden()
        geaendert = w.git(self.u.instanz, "status", "--porcelain")
        pfade = {l.split(maxsplit=1)[1] for l in geaendert.splitlines()}
        self.assertTrue(all(p.startswith((".github/ISSUE_TEMPLATE", "docs/_data", "docs/assets/logo")) or p == "config/instanz.yml"
                            for p in pfade), pfade)
        inst = self.u.daten("instanz")
        self.assertEqual(inst["traegerorganisation"]["name"], "Beispielamt")
        self.assertEqual(inst["instanz"]["titel"], "Test-Arbeitsraum")
        self.assertEqual(inst["kontakt"]["email"], "arbeitsraum@example.org")
        self.assertEqual(self.u.pruefen(), [])
        site = w.jekyll_build(self.u.instanz)
        if site:
            html = (site / "index.html").read_text(encoding="utf-8")
            self.assertIn("Beispielamt", html)
            self.assertIn("Test-Arbeitsraum", html)

    def test_US02_logo_und_farben(self):
        pathlib.Path(self.u.instanz / "assets" / "eigenes-logo.svg").write_text("<svg xmlns='http://www.w3.org/2000/svg'/>")
        self.u.konfigurieren({"traegerorganisation": {"logo": "assets/eigenes-logo.svg",
                                                      "farben": {"primaer": "#aa0000", "sekundaer": "#00aa00"}}})
        self.u.anwenden()
        self.assertTrue((self.u.instanz / "docs" / "assets" / "logo.svg").exists())
        inst = self.u.daten("instanz")
        self.assertEqual(inst["traegerorganisation"]["farben"]["primaer"], "#aa0000")
        layout = (self.u.instanz / "docs" / "_layouts" / "default.html").read_text(encoding="utf-8")
        self.assertIn("--primaer: {{ i.traegerorganisation.farben.primaer }}", layout)
        self.u.konfigurieren({"traegerorganisation": {"logo": "assets/fehlt.svg"}})
        self.assertTrue(any("Logo" in e for e in self.u.pruefen()))

    def test_US03_anwendungsfall_in_jedem_formular(self):
        self.u.anwenden()
        dateien = sorted(p.name for p in (self.u.instanz / ".github" / "ISSUE_TEMPLATE").glob("*.yml") if p.name != "config.yml")
        self.assertEqual(dateien, ["anforderung.yml", "fehler.yml", "frage.yml", "glossar.yml", "test.yml", "use-case.yml"])
        for d in dateien:
            f = self.u.formular(d)
            feld = next(x for x in f["body"] if x.get("id") == "anwendungsfall")
            self.assertEqual(feld["attributes"]["options"], ["Laden", "Online"], d)
            self.assertTrue(feld["validations"]["required"], d)
            hinweis = f["body"][0]["attributes"]["value"]
            self.assertIn("vertraulichen Geschäftsinformationen", hinweis, d)
            self.assertIn("echten Personendaten", hinweis, d)
        # eine Formularänderung von Hand fällt der Prüfung auf
        p = self.u.instanz / ".github" / "ISSUE_TEMPLATE" / "frage.yml"
        p.write_text(p.read_text(encoding="utf-8").replace("Laden", "Anders"), encoding="utf-8")
        self.assertTrue(any("frage.yml" in e for e in self.u.pruefen()))

    def test_US04_sektoren_steuern_den_abgleich(self):
        """AK-2: Ein Eintrag mit einem gewählten Sektor erscheint nach dem nächsten Abgleich in shared/."""
        self.u.konfigurieren({"sektoren": ["47"]})
        r, res = self.u.abgleich()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        ucs = {p.stem for p in (self.u.instanz / "shared" / "use-cases").glob("*.md")}
        # Abteilung 47, Klasse 4711 (zählt für 47), Abschnitt G (gilt für alle Abteilungen in G)
        self.assertEqual(ucs, {"zutritt-laden", "kasse-klasse", "abschnitt-g", "markiert"})
        self.assertNotIn("grosshandel", ucs)          # Abteilung 46 ist nicht gewählt
        self.assertNotIn("vorgemerkt", ucs)           # vorgemerkte Batch-Dateien werden nicht übernommen
        creds = {p.stem for p in (self.u.instanz / "shared" / "use-cases" / "credentials").glob("*.md")}
        self.assertEqual(creds, {"mitgliederausweis", "gutschein"})
        self.assertEqual({p.stem for p in (self.u.instanz / "shared" / "glossar").glob("*.md")}, {"verifier"})
        self.assertEqual({p.stem for p in (self.u.instanz / "shared" / "trustflow").glob("*.md")}, {"handel-zutritt"})
        # Markierung: «markiert» trägt kontexte = test-instanz
        self.assertTrue((self.u.instanz / "shared" / "use-cases" / "markiert.md").exists())
        # Kopfstück nach Ziff. 6.1
        import lib
        fm, _ = lib.read_md(self.u.instanz / "shared" / "use-cases" / "zutritt-laden.md")
        for k in ("id", "titel", "version", "kontexte", "sektoren", "quelle", "geaendert"):
            self.assertIn(k, fm)
        self.assertEqual(fm["stufe"], "signal")
        # Verweis Use Case <-> Trust Flow (Ziff. 4.7a)
        tf, _ = lib.read_md(self.u.instanz / "shared" / "trustflow" / "handel-zutritt.md")
        self.assertIn("zutritt-laden", tf["use_cases"])
        # Sektor abgewählt: Einträge werden im selben Abgleich entfernt
        self.u.konfigurieren({"sektoren": ["85"]})
        r, res = self.u.abgleich()
        ucs = {p.stem for p in (self.u.instanz / "shared" / "use-cases").glob("*.md")}
        self.assertEqual(ucs, {"schule", "markiert"})
        self.assertIn("shared/use-cases/zutritt-laden.md", res["entfernt"])
        # ungültiger Sektor
        self.u.konfigurieren({"sektoren": ["99"]})
        r, res = self.u.abgleich()
        self.assertNotEqual(r.returncode, 0)
        self.assertTrue(any("99" in e for e in res["fehler"]))

    def test_US05_ausschluesse(self):
        self.u.konfigurieren({"sektoren": ["47"], "ausschluesse": ["use-cases/abschnitt-g", "trustflow/handel-zutritt"]})
        self.u.abgleich()
        self.assertFalse((self.u.instanz / "shared" / "use-cases" / "abschnitt-g.md").exists())
        self.assertFalse((self.u.instanz / "shared" / "trustflow" / "handel-zutritt.md").exists())
        self.assertTrue((self.u.instanz / "shared" / "use-cases" / "zutritt-laden.md").exists())

    def test_US06_status_der_instanz_neben_der_stufe(self):
        self.u.konfigurieren({"sektoren": ["47"]})
        self.u.abgleich()
        (self.u.instanz / "docs" / "anwendungsfaelle" / "laden.md").write_text(
            "---\ntitle: Zutritt im Laden\nzentral_id: zutritt-laden\nstatus_instanz: in Erprobung\n---\n\nAusprägung im Laden.\n",
            encoding="utf-8")
        self.u.anwenden()
        e = next(x for x in self.u.daten("shared")["use-cases"] if x["id"] == "zutritt-laden")
        self.assertEqual((e["stufe"], e["status_instanz"]), ("signal", "in Erprobung"))
        self.assertTrue(e["link"].startswith("https://"))
        layout = (self.u.instanz / "docs" / "_layouts" / "eintrag.html").read_text(encoding="utf-8")
        self.assertIn("Stufe (zentral)", layout)
        self.assertIn("Status in dieser Instanz", layout)
        self.assertEqual(self.u.pruefen(), [])

    def test_US07_ziel_der_aktionen(self):
        self.u.konfigurieren({"aktionen": {"use_case": "zentral", "glossar": "instanz", "frage": "instanz",
                                           "credential": "zentral", "aenderung": "zentral", "trustflow": "zentral"}})
        self.u.anwenden()
        a = {x["id"]: x for x in self.u.daten("instanz")["aktionen_liste"]}
        self.assertEqual(set(a), {"use_case", "credential", "aenderung", "glossar", "trustflow", "frage", "test", "fehler"})
        self.assertIn("DIDAS-swiss/use-case-repository/issues/new?template=use-case-candidate.yml", a["use_case"]["url"])
        self.assertIn("beispiel-org/test-instanz/issues/new?template=glossar.yml", a["glossar"]["url"])
        self.assertIn("change-entry.yml", a["aenderung"]["url"])
        self.assertIn("new-flow.yml", a["trustflow"]["url"])
        # eine Aktion ohne Formular in der Instanz kann nicht auf «instanz» stehen
        self.u.konfigurieren({"aktionen": {"credential": "instanz"}})
        self.assertTrue(any("aktionen.credential" in e for e in self.u.pruefen()))

    def test_US08_vorlage_aktualisieren(self):
        self.u.anwenden()
        self.u.commit("Konfiguration")
        neu = self.u.tmp / "vorlage-neu"
        shutil.copytree(w.VORLAGE, neu, ignore=w.IGNORIEREN)
        (neu / "scripts" / "lib.py").write_text((neu / "scripts" / "lib.py").read_text(encoding="utf-8")
                                                + "\n# neue Version der Vorlage\n", encoding="utf-8")
        (neu / "docs" / "index.md").write_text("Inhalt der Vorlage, darf die Instanz nicht überschreiben\n", encoding="utf-8")
        vorher_index = (self.u.instanz / "docs" / "index.md").read_text(encoding="utf-8")
        vorher_cfg = (self.u.instanz / "config" / "instanz.yml").read_text(encoding="utf-8")
        r = self.u.skript("template_sync.py", "--vorlage", str(neu))
        self.assertIn("scripts/lib.py", r.stdout)
        self.assertIn("# neue Version der Vorlage", (self.u.instanz / "scripts" / "lib.py").read_text(encoding="utf-8"))
        self.assertEqual((self.u.instanz / "docs" / "index.md").read_text(encoding="utf-8"), vorher_index)
        self.assertEqual((self.u.instanz / "config" / "instanz.yml").read_text(encoding="utf-8"), vorher_cfg)
        self.assertEqual(self.u.formular("frage.yml")["body"][1]["attributes"]["options"], ["Laden", "Online"])


if __name__ == "__main__":
    unittest.main()
