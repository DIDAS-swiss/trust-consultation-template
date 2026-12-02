"""User Stories von Öffentlichkeit und beigezogenen Fachstellen (US-30, US-31)."""

import unittest

import werkzeug as w


class Oeffentlichkeit(unittest.TestCase):
    def setUp(self):
        self.u = w.Umgebung({"sektoren": ["47"]})
        self.u.abgleich()
        self.u.anwenden()

    def tearDown(self):
        self.u.aufraeumen()

    def test_US30_offizielle_quellen_zu_swiyu(self):
        s = (self.u.instanz / "docs" / "swiyu.md").read_text(encoding="utf-8")
        for q in ("https://swiyu-admin-ch.github.io/", "https://github.com/swiyu-admin-ch",
                  "trust-reg.trust-infra.swiyu.admin.ch", "identifier-reg.trust-infra.swiyu.admin.ch",
                  "trust-reg.trust-infra.swiyu-int.admin.ch"):
            self.assertIn(q, s)

    def test_US31_verbindliches_erkennbar(self):
        layout = (self.u.instanz / "docs" / "_layouts" / "eintrag.html").read_text(encoding="utf-8")
        self.assertIn("Kopie aus dem zentralen Repository", layout)
        for p in (self.u.instanz / "docs").rglob("*.md"):
            self.assertNotIn("/wiki", p.read_text(encoding="utf-8"), p.name)    # Wiki erscheint nicht auf der Website
        e = self.u.daten("shared")["use-cases"][0]
        self.assertIn("stufe", e)
        self.assertIn("status_instanz", e)


if __name__ == "__main__":
    unittest.main()
