"""User Stories der Teilnehmenden (US-10 bis US-17)."""

import json
import unittest

import werkzeug as w


class Teilnehmende(unittest.TestCase):
    def setUp(self):
        self.u = w.Umgebung({"sektoren": ["47"]})
        self.u.abgleich()
        self.u.anwenden()

    def tearDown(self):
        self.u.aufraeumen()

    def seite(self, name):
        return (self.u.instanz / "docs" / name).read_text(encoding="utf-8")

    def test_US10_konsultation_an_einem_ort(self):
        index = self.seite("index.md")
        for abschnitt in ("## Ausgangslage", "## Rechtsgrundlage", "## Ziel", "## Ablauf"):
            self.assertIn(abschnitt, index)
        ablauf = self.seite("ablauf.md")
        for phase in ("Einladung", "Trust Flow Mapping", "Erarbeitung von Lösungen", "Testplanung",
                      "Tests in der Sandbox", "Auswertung", "Ergebnis"):
            self.assertIn(phase, ablauf)
        self.assertIn("OECD Regulatory Sandbox Toolkit (2025)", ablauf)
        rollen = self.seite("rollen.md")
        for r in ("Trägerorganisation", "Orchestrator", "Teilnehmende", "Beigezogene Fachstellen"):
            self.assertIn(r, rollen)
        teilnahme = self.seite("teilnahme.md")
        for t in ("Teilnahmebedingungen", "Wettbewerbsrecht", "Datenschutz"):
            self.assertIn(t, teilnahme)
        for s in ("testplan.md", "use-cases.md", "glossar.md", "trustflows.md", "termine.md", "kontakt.md"):
            self.assertTrue((self.u.instanz / "docs" / s).exists(), s)
        nav = (self.u.instanz / "docs" / "_includes" / "nav.html").read_text(encoding="utf-8")
        for s in ("ablauf", "rollen", "teilnahme", "testplan", "use-cases", "trustflows", "glossar", "termine", "kontakt"):
            self.assertIn(s, nav)
        self.assertEqual(len(self.u.daten("vorlagen")), 6)

    def formular(self, datei, label):
        f = self.u.formular(datei)
        self.assertEqual(f["labels"], [label])
        return f

    def test_US11_frage(self):
        f = self.formular("frage.yml", "frage")
        self.assertEqual(next(x for x in f["body"] if x.get("id") == "adressat")["attributes"]["options"],
                         ["Trägerorganisation", "DIDAS"])

    def test_US12_test_anmelden(self):
        f = self.formular("test.yml", "test")
        optionen = next(x for x in f["body"] if x.get("id") == "personendaten")["attributes"]["options"]
        self.assertTrue(any("testkonzept-personendaten" in o for o in optionen))
        self.assertTrue((self.u.instanz / "vorlagen" / "testplan.md").exists())
        self.assertTrue((self.u.instanz / "vorlagen" / "testkonzept-personendaten.md").exists())

    def test_US13_use_case_vorschlagen_bis_beitrag(self):
        f = self.formular("use-case.yml", "use-case")
        body = w.issue_text(f, {"anwendungsfall": "Laden", "titel": "Berechtigung beim Zutritt prüfen",
                                "zusammenfassung": "Eine Zutrittskontrolle prüft die Mitgliedschaft.",
                                "pruefstelle": "Zutrittskontrolle",
                                "pruefstellen_frage": "membership: Gehören Sie zu einer Gruppe?",
                                "fakten": "- Mitgliedschaft gültig", "sektoren": "47",
                                "quellen": "- https://example.org/quelle"})
        issue = {"number": 12, "title": "[Use Case] Berechtigung beim Zutritt prüfen", "body": body,
                 "labels": [{"name": "use-case"}, {"name": "angenommen"}]}
        (self.u.tmp / "issue.json").write_text(json.dumps(issue), encoding="utf-8")
        r = self.u.skript("issue_to_beitrag.py", str(self.u.tmp / "issue.json"))
        import lib
        fm, text = lib.read_md(r.stdout.strip())
        self.assertEqual(fm["id"], "berechtigung-beim-zutritt-pruefen")
        self.assertEqual((fm["art"], fm["anwendungsfall"], fm["pruefstellen_frage"]), ("use-cases", "Laden", "membership"))
        self.assertEqual(fm["sektoren"], ["47"])
        self.assertEqual(fm["quelle"], "beispiel-org/test-instanz#12")
        self.assertIn("Mitgliedschaft", text)
        self.assertNotIn("stufe", fm)
        self.assertEqual(self.u.pruefen(), [])

    def test_US14_begriff_vorschlagen_bis_beitrag(self):
        f = self.formular("glossar.yml", "glossar")
        body = w.issue_text(f, {"anwendungsfall": "Online", "aenderungsart": "Neuer Begriff", "begriff": "Zutrittsnachweis",
                                "definition": "Nachweis, der eine Person zum Betreten berechtigt.",
                                "quellen": "- Norm X, Ziff. 1"})
        issue = {"number": 13, "title": "[Begriff] Zutrittsnachweis", "body": body, "labels": ["glossar"]}
        (self.u.tmp / "issue.json").write_text(json.dumps(issue), encoding="utf-8")
        r = self.u.skript("issue_to_beitrag.py", str(self.u.tmp / "issue.json"))
        import lib
        fm, text = lib.read_md(r.stdout.strip())
        self.assertEqual((fm["id"], fm["art"], fm["titel"]), ("zutrittsnachweis", "glossar", "Zutrittsnachweis"))
        self.assertEqual(self.u.pruefen(), [])

    def test_US15_anforderung(self):
        f = self.formular("anforderung.yml", "anforderung")
        self.assertIn("«muss»", next(x for x in f["body"] if x.get("id") == "anforderung")["attributes"]["description"])

    def test_US16_fehler(self):
        self.formular("fehler.yml", "fehler")

    def test_US17_zentrale_eintraege_sichtbar(self):
        shared = self.u.daten("shared")
        e = next(x for x in shared["use-cases"] if x["id"] == "zutritt-laden")
        self.assertEqual(e["seite"], "eintraege/use-cases/zutritt-laden.html")
        self.assertIn("change-entry.yml", e["formular_aenderung"])
        self.assertTrue((self.u.instanz / "docs" / "eintraege" / "use-cases" / "zutritt-laden.md").exists())
        seite = self.seite("use-cases.md")
        for s in ("use-case-candidate.yml", "credential-signal.yml", "change-entry.yml", "Project Board", "Stufe (zentral)"):
            self.assertIn(s, seite)
        self.assertIn("new-term.yml", self.seite("glossar.md"))
        self.assertIn("new-flow.yml", self.seite("trustflows.md"))


if __name__ == "__main__":
    unittest.main()
