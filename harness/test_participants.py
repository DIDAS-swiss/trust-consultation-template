"""User stories of the participants (US-10 to US-19)."""

import json
import unittest

import tools as t


class Participants(unittest.TestCase):
    def setUp(self):
        self.s = t.Setup({"sectors": ["47"]})
        self.s.sync()
        self.s.apply()

    def tearDown(self):
        self.s.cleanup()

    def page(self, name):
        return (self.s.instance / "docs" / name).read_text(encoding="utf-8")

    def form(self, file, label):
        f = self.s.form(file)
        self.assertEqual(f["labels"], [label])
        return f

    def convert(self, issue):
        (self.s.tmp / "issue.json").write_text(json.dumps(issue), encoding="utf-8")
        r = self.s.script("issue_to_contribution.py", str(self.s.tmp / "issue.json"))
        import lib
        return lib.read_md(r.stdout.strip())

    def test_US10_consultation_in_one_place(self):
        index = self.page("index.md")
        for section in ("## Background", "## Legal basis", "## Goal", "## Process"):
            self.assertIn(section, index)
        process = self.page("process.md")
        for phase in ("Invitation", "Trust flow mapping", "Developing solutions", "Test planning",
                      "Tests in the sandbox", "Evaluation", "Result"):
            self.assertIn(phase, process)
        self.assertIn("OECD Regulatory Sandbox Toolkit (2025)", process)
        self.assertTrue(self.s.data("instance")["sources"]["oecd_sandbox_toolkit"].startswith("https://www.oecd.org/"))
        roles = self.page("roles.md")
        for r in ("Host organisation", "Orchestrator", "Participants", "Consulted bodies"):
            self.assertIn(r, roles)
        participation = self.page("participation.md")
        for x in ("participation terms", "Competition law", "Data protection"):
            self.assertIn(x, participation)
        for p in ("test-plan.md", "use-cases.md", "glossary.md", "trust-flows.md", "schedule.md", "contact.md", "questions.md"):
            self.assertTrue((self.s.instance / "docs" / p).exists(), p)
        self.assertEqual(len(self.s.data("templates")), 6)

    def test_US11_question(self):
        f = self.form("question.yml", "question")
        self.assertEqual(next(x for x in f["body"] if x.get("id") == "addressee")["attributes"]["options"],
                         ["Host organisation", "DIDAS"])

    def test_US12_register_a_test(self):
        f = self.form("test.yml", "test")
        options = next(x for x in f["body"] if x.get("id") == "personal_data")["attributes"]["options"]
        self.assertTrue(any("test-concept-personal-data" in o for o in options))
        self.assertTrue((self.s.instance / "templates" / "test-plan.md").exists())

    def test_US13_propose_a_use_case_up_to_contribution(self):
        f = self.form("use-case.yml", "use-case")
        body = t.issue_text(f, {"scenario": "Shop", "title": "Check entitlement at entry",
                                "summary": "An entry control checks the membership.", "verifier": "entry control",
                                "verifier_question": "membership: Do you belong to a group?",
                                "facts": "- membership valid", "sectors": "47 · Retail trade, except of motor vehicles and motorcycles, Other (name it in the summary)", "references": "- https://example.org/source"})
        fm, text = self.convert({"number": 12, "title": "[Use case] Check entitlement at entry", "body": body,
                                 "labels": [{"name": "use-case"}, {"name": "accepted"}]})
        self.assertEqual(fm["id"], "check-entitlement-at-entry")
        self.assertEqual((fm["kind"], fm["scenario"], fm["verifier_question"], fm["sectors"]),
                         ("use-cases", "Shop", "membership", ["47"]))
        self.assertEqual(fm["source"], "example-org/test-instance#12")
        self.assertIn("membership", text)
        self.assertNotIn("stage", fm)
        self.assertEqual(self.s.check(), [])

    def test_US14_propose_a_term_up_to_contribution(self):
        f = self.form("glossary.yml", "glossary")
        body = t.issue_text(f, {"scenario": "Online", "change_type": "New term", "term": "Entry proof",
                                "definition": "Proof that entitles a person to enter.", "references": "- Standard X, cl. 1"})
        fm, _ = self.convert({"number": 13, "title": "[Term] Entry proof", "body": body, "labels": ["glossary"]})
        self.assertEqual((fm["id"], fm["kind"], fm["title"]), ("entry-proof", "glossary", "Entry proof"))
        self.assertEqual(self.s.check(), [])

    def test_US15_requirement(self):
        f = self.form("requirement.yml", "requirement")
        self.assertIn("'must'", next(x for x in f["body"] if x.get("id") == "requirement")["attributes"]["description"])

    def test_US16_bug(self):
        self.form("bug.yml", "bug")

    def test_US17_central_entries_visible(self):
        e = next(x for x in self.s.data("shared")["use-cases"] if x["id"] == "shop-entry")
        self.assertEqual(e["page"], "entries/use-cases/shop-entry.html")
        self.assertIn("change-entry.yml", e["change_form"])
        self.assertTrue((self.s.instance / "docs" / "entries" / "use-cases" / "shop-entry.md").exists())
        page = self.page("use-cases.md")
        for x in ("use-case-candidate.yml", "credential-signal.yml", "change-entry.yml", "Project board", "didas.html"):
            self.assertIn(x, page)
        self.assertIn("new-term.yml", self.page("glossary.md"))
        self.assertIn("new-flow.yml", self.page("trust-flows.md"))

    def test_US18_question_forwarded_as_change_request(self):
        f = self.form("question.yml", "question")
        body = t.issue_text(f, {"scenario": "Online", "addressee": "DIDAS",
                                "question": "The sandbox offers no status list for test credentials."})
        fm, text = self.convert({"number": 21, "title": "[Question] Status lists in the sandbox", "body": body,
                                 "labels": ["question", "change-request"]})
        self.assertEqual((fm["id"], fm["kind"], fm["title"]), ("question-21", "change-requests", "Status lists in the sandbox"))
        self.assertIn("status list", text)
        # the host organisation has to complete the change request before the merge
        errors = self.s.check()
        self.assertTrue(any("aspect" in e for e in errors) and any("outcome" in e for e in errors), errors)
        import lib
        path = self.s.instance / "contributions" / "change-requests" / "question-21.md"
        fm.update({"aspect": "Infrastructure: registries, status lists, environments, availability, operation",
                   "sectors": ["Cross-sector / all"], "affected": "Issuers testing in the sandbox.",
                   "outcome": "Status lists are available in the sandbox."})
        lib.write_md(path, fm, text)
        self.assertEqual(self.s.check(), [])

    def test_US19_answers_for_all(self):
        issues = [
            {"number": 30, "title": "[Question] Date of the workshop", "state": "closed", "html_url": "https://x/30",
             "labels": [{"name": "question"}, {"name": "for-all"}]},
            {"number": 31, "title": "[Question] Open", "state": "open", "html_url": "https://x/31",
             "labels": [{"name": "question"}, {"name": "for-all"}]},
            {"number": 32, "title": "[Question] Bilateral", "state": "closed", "html_url": "https://x/32",
             "labels": [{"name": "question"}]},
        ]
        (self.s.tmp / "questions.json").write_text(json.dumps(issues), encoding="utf-8")
        self.s.apply(str(self.s.tmp / "questions.json"))
        self.assertEqual([q["number"] for q in self.s.data("questions")], [30])
        self.assertIn("for-all", self.page("questions.md"))


if __name__ == "__main__":
    unittest.main()
