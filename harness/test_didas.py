"""User stories of DIDAS (US-20 to US-25), acceptance criteria AC-3 and AC-4."""

import base64
import csv
import io
import unittest

import tools as t


class FakeGitHub:
    """Takes the REST calls of contribute.py and answers them the way GitHub does."""

    def __init__(self):
        self.refs, self.files, self.pulls, self.issues = {}, {}, [], []

    def api(self, method, path, body=None):
        if method == "GET" and path.startswith("/search/issues"):
            return {"total_count": 0, "items": []}
        parts = path.split("?")[0].split("/")
        repo = f"{parts[2]}/{parts[3]}"
        if method == "POST" and path.endswith("/issues"):
            self.issues.append(dict(body, repo=repo))
            return {"html_url": f"https://github.com/{repo}/issues/{len(self.issues)}"}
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
            if method == "GET":
                return None
            self.files[(repo, path.split("/contents/")[1].split("?")[0])] = body
            return {}
        if method == "GET" and path.split("?")[0].endswith("/pulls"):
            return []
        if method == "POST" and path.endswith("/pulls"):
            self.pulls.append(dict(body, repo=repo))
            return {"html_url": f"https://github.com/{repo}/pull/{len(self.pulls)}"}
        raise AssertionError(f"unexpected call {method} {path}")


class Didas(unittest.TestCase):
    def setUp(self):
        self.s = t.Setup({"sectors": ["47"]})
        self.s.sync()
        self.s.apply()
        self.s.commit("sync")

    def tearDown(self):
        self.s.cleanup()

    def contribution(self, rel, text):
        p = self.s.instance / "contributions" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def test_US20_contribution_becomes_pull_request(self):
        """AC-3: a new file under contributions/ creates a pull request in the central repository."""
        self.contribution("use-cases/entry-check.md",
                          "---\nid: entry-check\ntitle: Check entitlement at entry\nkind: use-cases\n"
                          "source: example-org/test-instance#12\nchanged: '2026-12-03'\nsectors: ['47']\n"
                          "verifier: entry control\nverifier_question: membership\nfacts: [membership valid]\n"
                          "references: [https://example.org/source]\n---\n\nAn entry control checks the membership.\n")
        self.contribution("glossary/entry-proof.md",
                          "---\nid: entry-proof\ntitle: Entry proof\nkind: glossary\nsource: example-org/test-instance#13\n"
                          "changed: '2026-12-03'\nreferences: [Standard X]\n---\n\nProof that entitles a person to enter.\n")
        self.assertEqual(self.s.check(), [])
        import contribute
        gh = FakeGitHub()
        urls = contribute.execute(contribute.plan(self.s.instance), gh, log=lambda *_: None)
        self.assertEqual(len(gh.pulls), 2)
        uc = next(p for p in gh.pulls if p["repo"] == "DIDAS-swiss/use-case-repository")
        self.assertEqual(uc["head"], "contribution/test-instance")
        text = base64.b64decode(gh.files[("DIDAS-swiss/use-case-repository", "intake/_contribution-test-instance.csv")]["content"]).decode()
        row = next(csv.DictReader(io.StringIO(text)))
        self.assertEqual((row["id"], row["sectors"], row["contexts"], row["stage"]),
                         ("entry-check", "ISIC-47", "test-instance", "signal"))
        self.assertIn("example-org/test-instance#12", row["review_notes"])      # source names the instance
        self.assertIn(("DIDAS-swiss/didas-glossary", "spec/terms-definitions/entry-proof.md"), gh.files)
        self.assertEqual(len(urls), 2)

    def test_US20_change_request_reaches_swiyu_change_requests(self):
        self.contribution("change-requests/question-21.md",
                          "---\nid: question-21\ntitle: Status lists in the sandbox\nkind: change-requests\n"
                          "source: example-org/test-instance#21\nchanged: '2026-12-03'\nscenario: Online\n"
                          "aspect: 'Infrastructure: registries, status lists, environments, availability, operation'\n"
                          "sectors: ['Cross-sector / all']\naffected: Issuers testing in the sandbox.\n"
                          "outcome: Status lists are available in the sandbox.\n---\n\n"
                          "The sandbox offers no status list for test credentials.\n")
        self.assertEqual(self.s.check(), [])
        import contribute
        gh = FakeGitHub()
        contribute.execute(contribute.plan(self.s.instance), gh, log=lambda *_: None)
        issue = gh.issues[0]
        self.assertEqual(issue["repo"], "DIDAS-swiss/swiyu-change-requests")
        self.assertEqual(issue["labels"], ["change-request", "status: discussion", "needs-steward"])
        for part in ("### Primary aspect\n\nInfrastructure", "### Problem\n\nThe sandbox offers no status list",
                     "### Who is affected\n\nIssuers", "### Requested outcome\n\nStatus lists",
                     "### Sectors affected\n\nCross-sector / all", "example-org/test-instance#21",
                     "<!-- contribution-change-request test-instance/question-21.md -->"):
            self.assertIn(part, issue["body"])

    def test_US21_shared_only_through_the_sync(self):
        """AC-4: a direct change in shared/ is rejected in the pull request."""
        t.git(self.s.instance, "checkout", "-q", "-b", "edit")
        p = self.s.instance / "shared" / "use-cases" / "shop-entry.md"
        p.write_text(p.read_text(encoding="utf-8").replace("Check entitlement", "Changed"), encoding="utf-8")
        self.s.commit("direct change")
        errors = self.s.check("--base", "main", "--head-branch", "edit")
        self.assertTrue(any("shared/" in e and "sync" in e for e in errors), errors)
        t.git(self.s.instance, "checkout", "-q", "main")
        t.git(self.s.instance, "checkout", "-q", "-b", "automation/sync-shared")
        p.write_text(p.read_text(encoding="utf-8").replace("Check entitlement", "New central state"), encoding="utf-8")
        self.s.commit("sync")
        self.assertEqual(self.s.check("--base", "main", "--head-branch", "automation/sync-shared"), [])
        (self.s.instance / "docs" / "schedule.md").write_text("Other change\n", encoding="utf-8")
        self.s.commit("sync with another change")
        self.assertTrue(any("only shared/" in e for e in self.s.check("--base", "main", "--head-branch", "automation/sync-shared")))

    def test_US22_stage_only_central(self):
        self.contribution("use-cases/x.md", "---\nid: x\ntitle: X\nkind: use-cases\nsource: q\nchanged: '2026-12-03'\nstage: qualified\n---\n\nText\n")
        self.assertTrue(any("stage" in e and "6a.2" in e for e in self.s.check()))
        (self.s.instance / "contributions" / "use-cases" / "x.md").unlink()
        (self.s.instance / "docs" / "scenarios" / "shop.md").write_text(
            "---\ntitle: Shop\ncentral_id: shop-entry\nstage: active\n---\n\nText\n", encoding="utf-8")
        self.assertTrue(any("instance_status" in e for e in self.s.check()))

    def test_US23_request_for_a_higher_stage(self):
        self.contribution("evidence/shop-entry.md",
                          "---\nid: shop-entry\nkind: evidence\nsource: example-org/test-instance\ntarget_stage: candidate\n"
                          "evidence_items: [Test report 1, Workshop minutes 2]\n---\n\nTests in the sandbox confirm the flow.\n")
        self.assertEqual(self.s.check(), [])
        import contribute
        gh = FakeGitHub()
        contribute.execute([a for a in contribute.plan(self.s.instance) if a["type"] == "issue"], gh, log=lambda *_: None)
        issue = gh.issues[0]
        self.assertEqual((issue["repo"], issue["labels"]), ("DIDAS-swiss/use-case-repository", ["change"]))
        for part in ("### Entry\n\nshop-entry", "### Kind of change\n\nStage transition",
                     "### Proposed stage (stage transitions only)\n\ncandidate", "### Evidence and sources", "Test report 1"):
            self.assertIn(part, issue["body"])
        self.contribution("evidence/wrong.md", "---\nid: y\nkind: evidence\nsource: q\ntarget_stage: high\n---\n\nText\n")
        self.assertTrue(any("target_stage" in e for e in self.s.check()))

    def test_US24_template_without_host_content(self):
        self.s.configure({"is_template": True})
        (self.s.instance / "docs" / "schedule.md").write_text("# Schedule\n\nWorkshop on tobacco with the FOPH.\n", encoding="utf-8")
        errors = self.s.check()
        self.assertTrue(any("tobacco" in e for e in errors) and any("FOPH" in e for e in errors), errors)
        self.s.configure({"is_template": False})
        self.assertFalse(any("template" in e and "1.4" in e for e in self.s.check()))

    def test_US24_the_template_itself_is_neutral(self):
        r = t.run(t.TEMPLATE, "scripts/checks.py", check=False)
        self.assertIn("0 errors", r.stdout, r.stdout)

    def test_US25_writing_rules(self):
        self.assertIn("## Writing rules", (self.s.instance / "CONTRIBUTING.md").read_text(encoding="utf-8"))
        (self.s.instance / "docs" / "schedule.md").write_text("# Schedule\n\nA seamless process, not only today but also tomorrow.\n", encoding="utf-8")
        errors = self.s.check()
        self.assertTrue(any("seamless" in e for e in errors) and any("not only" in e for e in errors), errors)
        (self.s.instance / "docs" / "schedule.md").write_text("# Schedule\n\nDie Strasse heißt Grosse Gasse.\n", encoding="utf-8")
        self.assertTrue(any("'ß'" in e for e in self.s.check()))
        for p in (self.s.instance / ".github" / "ISSUE_TEMPLATE").glob("*.yml"):     # generated texts follow the rules
            self.assertNotIn("ß", p.read_text(encoding="utf-8"), p.name)


if __name__ == "__main__":
    unittest.main()
