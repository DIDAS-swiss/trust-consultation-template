"""User Stories von DIDAS (US-20 bis US-25) und Abnahmekriterien AK-3, AK-4."""

import csv
import io
import unittest

import werkzeug as w


class FakeGitHub:
    """Nimmt die REST-Aufrufe von contribute.py entgegen, wie GitHub sie beantwortet."""

    def __init__(self):
        self.refs, self.files, self.pulls, self.issues, self.calls = {}, {}, [], [], []

    def api(self, method, path, body=None):
        self.calls.append((method, path))
        if method == "GET" and path.startswith("/search/issues"):
            return {"total_count": 0, "items": []}
        if method == "POST" and path.endswith("/issues"):
            self.issues.append(dict(body, repo=path.split("/")[2] + "/" + path.split("/")[3]))
            return {"html_url": f"https://github.com{path}/{len(self.issues)}"}
        parts = path.split("?")[0].split("/")
        repo = f"{parts[2]}/{parts[3]}"
        if method == "GET" and len(parts) == 4:
            return {"default_branch": "main"}
        if "/git/ref/heads/" in path:
            ref = path.split("/git/ref/heads/")[1]
            if ref == "main":
                return {"object": {"sha": "abc"}}
            return {"object": {"sha": "def"}} if (repo, ref) in self.refs else None
        if method == "POST" and path.endswith("/git/refs"):
            self.refs[(repo, body["ref"].split("refs/heads/")[1])] = body["sha"]
            return {}
        if "/contents/" in path:
            fp = path.split("/contents/")[1].split("?")[0]
            if method == "GET":
                return None
            self.files[(repo, fp)] = body
            return {}
        if method == "GET" and path.split("?")[0].endswith("/pulls"):
            return []
        if method == "POST" and path.endswith("/pulls"):
            self.pulls.append(dict(body, repo=repo))
            return {"html_url": f"https://github.com/{repo}/pull/{len(self.pulls)}"}
        raise AssertionError(f"unerwarteter Aufruf {method} {path}")


class Didas(unittest.TestCase):
    def setUp(self):
        self.u = w.Umgebung({"sektoren": ["47"]})
        self.u.abgleich()
        self.u.anwenden()
        self.u.commit("Abgleich")

    def tearDown(self):
        self.u.aufraeumen()

    def beitrag(self, rel, text):
        p = self.u.instanz / "beitraege" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def test_US20_beitrag_wird_pull_request(self):
        """AK-3: Eine neue Datei unter beitraege/ erzeugt einen Pull Request im zentralen Repository."""
        self.beitrag("use-cases/zutritt-pruefen.md",
                     "---\nid: zutritt-pruefen\ntitel: Berechtigung beim Zutritt prüfen\nart: use-cases\n"
                     "quelle: beispiel-org/test-instanz#12\ngeaendert: '2026-12-02'\nsektoren: ['47']\n"
                     "pruefstelle: Zutrittskontrolle\npruefstellen_frage: membership\nfakten: [Mitgliedschaft gültig]\n"
                     "quellen: [https://example.org/quelle]\n---\n\nEine Zutrittskontrolle prüft die Mitgliedschaft.\n")
        self.beitrag("glossar/zutrittsnachweis.md",
                     "---\nid: zutrittsnachweis\ntitel: Zutrittsnachweis\nart: glossar\nquelle: beispiel-org/test-instanz#13\n"
                     "geaendert: '2026-12-02'\nquellen: [Norm X]\n---\n\nNachweis, der zum Betreten berechtigt.\n")
        self.assertEqual(self.u.pruefen(), [])
        import contribute
        actions = contribute.plan(self.u.instanz)
        gh = FakeGitHub()
        urls = contribute.execute(actions, gh, log=lambda *_: None)
        self.assertEqual(len(gh.pulls), 2)
        uc = next(p for p in gh.pulls if p["repo"] == "DIDAS-swiss/use-case-repository")
        self.assertEqual(uc["head"], "beitrag/test-instanz")
        import base64
        csvtext = base64.b64decode(gh.files[("DIDAS-swiss/use-case-repository", "intake/_beitrag-test-instanz.csv")]["content"]).decode()
        row = next(csv.DictReader(io.StringIO(csvtext)))
        self.assertEqual((row["id"], row["sectors"], row["kontexte"], row["stage"]),
                         ("zutritt-pruefen", "ISIC-47", "test-instanz", "signal"))
        self.assertIn("beispiel-org/test-instanz#12", row["review_notes"])        # Feld quelle nennt die Instanz
        self.assertIn(("DIDAS-swiss/didas-glossary", "spec/terms-definitions/zutrittsnachweis.md"), gh.files)
        self.assertEqual(len(urls), 2)

    def test_US21_shared_nur_durch_abgleich(self):
        """AK-4: Eine direkte Änderung in shared/ wird im Pull Request abgelehnt."""
        w.git(self.u.instanz, "checkout", "-q", "-b", "aenderung")
        p = self.u.instanz / "shared" / "use-cases" / "zutritt-laden.md"
        p.write_text(p.read_text(encoding="utf-8").replace("Check entitlement", "Geändert"), encoding="utf-8")
        self.u.commit("direkte Änderung")
        fehler = self.u.pruefen("--base", "main", "--head-branch", "aenderung")
        self.assertTrue(any("shared/" in e and "Abgleich" in e for e in fehler), fehler)
        # der Abgleich selbst darf shared/ ändern, aber nichts anderes
        w.git(self.u.instanz, "checkout", "-q", "main")
        w.git(self.u.instanz, "checkout", "-q", "-b", "automation/sync-shared")
        p.write_text(p.read_text(encoding="utf-8").replace("Check entitlement", "Neuer zentraler Stand"), encoding="utf-8")
        self.u.commit("Abgleich")
        self.assertEqual(self.u.pruefen("--base", "main", "--head-branch", "automation/sync-shared"), [])
        (self.u.instanz / "docs" / "termine.md").write_text("Fremde Änderung\n", encoding="utf-8")
        self.u.commit("Abgleich mit fremder Änderung")
        self.assertTrue(any("nur shared/" in e for e in self.u.pruefen("--base", "main", "--head-branch", "automation/sync-shared")))

    def test_US22_stufe_nur_zentral(self):
        self.beitrag("use-cases/x.md", "---\nid: x\ntitel: X\nart: use-cases\nquelle: q\ngeaendert: '2026-12-02'\nstufe: qualified\n---\n\nText\n")
        self.assertTrue(any("stufe" in e and "6a.2" in e for e in self.u.pruefen()))
        (self.u.instanz / "beitraege" / "use-cases" / "x.md").unlink()
        (self.u.instanz / "docs" / "anwendungsfaelle" / "laden.md").write_text(
            "---\ntitle: Laden\nzentral_id: zutritt-laden\nstufe: active\n---\n\nText\n", encoding="utf-8")
        self.assertTrue(any("status_instanz" in e for e in self.u.pruefen()))

    def test_US23_antrag_auf_hoehere_stufe(self):
        self.beitrag("evidenz/zutritt-laden.md",
                     "---\nid: zutritt-laden\nart: evidenz\nquelle: beispiel-org/test-instanz\nziel_stufe: candidate\n"
                     "nachweise: [Testbericht 1, Workshop-Protokoll 2]\n---\n\nTests in der Sandbox bestätigen den Ablauf.\n")
        self.assertEqual(self.u.pruefen(), [])
        import contribute
        actions = contribute.plan(self.u.instanz)
        a = next(x for x in actions if x["art"] == "issue")
        gh = FakeGitHub()
        contribute.execute([a], gh, log=lambda *_: None)
        issue = gh.issues[0]
        self.assertEqual(issue["repo"], "DIDAS-swiss/use-case-repository")
        self.assertEqual(issue["labels"], ["change"])
        for teil in ("### Entry\n\nzutritt-laden", "### Kind of change\n\nStage transition",
                     "### Proposed stage (stage transitions only)\n\ncandidate", "### Evidence and sources", "Testbericht 1"):
            self.assertIn(teil, issue["body"])
        self.beitrag("evidenz/falsch.md", "---\nid: y\nart: evidenz\nquelle: q\nziel_stufe: hoch\n---\n\nText\n")
        self.assertTrue(any("ziel_stufe" in e for e in self.u.pruefen()))

    def test_US24_vorlage_ohne_inhalte_einer_traegerorganisation(self):
        self.u.konfigurieren({"ist_vorlage": True})
        (self.u.instanz / "docs" / "termine.md").write_text("# Termine\n\nWorkshop zur Altersprüfung mit dem BAG.\n", encoding="utf-8")
        fehler = self.u.pruefen()
        self.assertTrue(any("Altersprüfung" in e for e in fehler) and any("BAG" in e for e in fehler), fehler)
        self.u.konfigurieren({"ist_vorlage": False})
        self.assertFalse(any("Vorlage" in e for e in self.u.pruefen()))

    def test_US24_die_vorlage_selbst_ist_neutral(self):
        r = w.run(w.VORLAGE, "scripts/checks.py", check=False)
        self.assertIn("0 Fehler", r.stdout, r.stdout)

    def test_US25_schreibregeln(self):
        self.assertIn("## Schreibregeln", (self.u.instanz / "CONTRIBUTING.md").read_text(encoding="utf-8"))
        (self.u.instanz / "docs" / "termine.md").write_text("# Termine\n\nDie Strasse heisst Grosse Gasse; nicht nur heute, sondern auch morgen.\n", encoding="utf-8")
        fehler = self.u.pruefen()
        self.assertTrue(any("nicht nur" in e for e in fehler), fehler)
        (self.u.instanz / "docs" / "termine.md").write_text("# Termine\n\nDie Strasse heißt Grosse Gasse.\n", encoding="utf-8")
        self.assertTrue(any("«ß»" in e for e in self.u.pruefen()))
        # erzeugte Texte (Formulare) unterliegen denselben Regeln und halten sie ein
        for p in (self.u.instanz / ".github" / "ISSUE_TEMPLATE").glob("*.yml"):
            self.assertNotIn("ß", p.read_text(encoding="utf-8"), p.name)


if __name__ == "__main__":
    unittest.main()
