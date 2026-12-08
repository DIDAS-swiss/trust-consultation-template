"""User stories of the public and consulted bodies (US-30, US-31)."""

import unittest

import tools as t


class Public(unittest.TestCase):
    def setUp(self):
        self.s = t.Setup({"sectors": ["47"]})
        self.s.sync()
        self.s.apply()

    def tearDown(self):
        self.s.cleanup()

    def test_US30_official_swiyu_sources(self):
        page = (self.s.instance / "docs" / "swiyu.md").read_text(encoding="utf-8")
        for q in ("https://swiyu-admin-ch.github.io/", "https://github.com/swiyu-admin-ch",
                  "trust-reg.trust-infra.swiyu.admin.ch", "identifier-reg.trust-infra.swiyu.admin.ch",
                  "trust-reg.trust-infra.swiyu-int.admin.ch"):
            self.assertIn(q, page)

    def test_US31_what_is_binding_is_recognisable(self):
        layout = (self.s.instance / "docs" / "_layouts" / "entry.html").read_text(encoding="utf-8")
        self.assertIn("{% include didas.html %} Copy from the DIDAS repository", layout)
        for p in (self.s.instance / "docs").rglob("*.md"):
            self.assertNotIn("/wiki", p.read_text(encoding="utf-8"), p.name)    # the wiki does not appear on the website
        e = self.s.data("shared")["use-cases"][0]
        self.assertIn("stage", e)
        self.assertIn("instance_status", e)


if __name__ == "__main__":
    unittest.main()
