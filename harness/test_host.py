"""User stories of the host organisation (US-01 to US-08), acceptance criteria AC-1 and AC-2."""

import pathlib
import shutil
import unittest

import tools as t


class HostOrganisation(unittest.TestCase):
    def setUp(self):
        self.s = t.Setup()

    def tearDown(self):
        self.s.cleanup()

    def test_US01_instance_with_configuration_only(self):
        """AC-1: an instance created from the template publishes the website without code changes."""
        self.s.apply()
        status = t.git(self.s.instance, "status", "--porcelain")
        paths = {l.split(maxsplit=1)[1] for l in status.splitlines()}
        self.assertTrue(all(p.startswith(".github/ISSUE_TEMPLATE") for p in paths), paths)
        inst = self.s.data("instance")
        self.assertEqual(inst["host_organisation"]["name"], "Example office")
        self.assertEqual(inst["instance"]["title"], "Test workspace")
        self.assertEqual(inst["contact"]["email"], "workspace@example.org")
        self.assertEqual(self.s.check(), [])
        site = t.jekyll_build(self.s.instance)
        if site:
            html = (site / "index.html").read_text(encoding="utf-8")
            self.assertIn("Example office", html)
            self.assertIn("Test workspace", html)

    def test_US02_logo_and_colours(self):
        pathlib.Path(self.s.instance / "assets" / "own-logo.svg").write_text("<svg xmlns='http://www.w3.org/2000/svg'/>")
        self.s.configure({"host_organisation": {"logo": "assets/own-logo.svg",
                                                "colours": {"primary": "#aa0000", "secondary": "#00aa00"}}})
        self.s.apply()
        self.assertTrue((self.s.instance / "docs" / "assets" / "logo.svg").exists())
        self.assertEqual(self.s.data("instance")["host_organisation"]["colours"]["primary"], "#aa0000")
        layout = (self.s.instance / "docs" / "_layouts" / "default.html").read_text(encoding="utf-8")
        self.assertIn("--primary: {{ i.host_organisation.colours.primary }}", layout)
        self.s.configure({"host_organisation": {"logo": "assets/missing.svg"}})
        self.assertTrue(any("logo" in e for e in self.s.check()))

    def test_US03_scenario_in_every_form(self):
        self.s.apply()
        files = sorted(p.name for p in (self.s.instance / ".github" / "ISSUE_TEMPLATE").glob("*.yml") if p.name != "config.yml")
        self.assertEqual(files, ["bug.yml", "glossary.yml", "question.yml", "requirement.yml", "test.yml", "use-case.yml"])
        for f in files:
            form = self.s.form(f)
            field = next(x for x in form["body"] if x.get("id") == "scenario")
            self.assertEqual(field["attributes"]["options"], ["Shop", "Online", "Other"], f)
            self.assertTrue(field["validations"]["required"], f)
            notice = form["body"][0]["attributes"]["value"]
            self.assertIn("confidential business information", notice, f)
            self.assertIn("real personal data", notice, f)
        sectors = next(x for x in self.s.form("use-case.yml")["body"] if x.get("id") == "sectors")
        self.assertEqual((sectors["type"], sectors["attributes"]["multiple"]), ("dropdown", True))
        self.assertTrue(any(o.startswith("47 · ") for o in sectors["attributes"]["options"]))
        self.assertTrue(sectors["attributes"]["options"][-1].startswith("Other"))
        p = self.s.instance / ".github" / "ISSUE_TEMPLATE" / "question.yml"
        p.write_text(p.read_text(encoding="utf-8").replace("Shop", "Other"), encoding="utf-8")
        self.assertTrue(any("question.yml" in e for e in self.s.check()))

    def test_US04_sectors_drive_the_sync(self):
        """AC-2: an entry with a chosen sector appears in shared/ after the next sync."""
        self.s.configure({"sectors": ["47"]})
        r, res = self.s.sync()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        ucs = {p.stem for p in (self.s.instance / "shared" / "use-cases").glob("*.md")}
        # division 47, class 4711 (counts for 47), section G (applies to all divisions in G), marked entry
        self.assertEqual(ucs, {"shop-entry", "checkout-class", "section-g", "marked"})
        creds = {p.stem for p in (self.s.instance / "shared" / "use-cases" / "credentials").glob("*.md")}
        self.assertEqual(creds, {"membership-card", "voucher"})
        self.assertEqual({p.stem for p in (self.s.instance / "shared" / "glossary").glob("*.md")}, {"verifier"})
        self.assertEqual({p.stem for p in (self.s.instance / "shared" / "trust-flows").glob("*.md")}, {"retail-entry"})
        import lib
        fm, _ = lib.read_md(self.s.instance / "shared" / "use-cases" / "shop-entry.md")
        for k in ("id", "title", "version", "contexts", "sectors", "source", "changed"):
            self.assertIn(k, fm)
        self.assertEqual(fm["stage"], "signal")
        tf, _ = lib.read_md(self.s.instance / "shared" / "trust-flows" / "retail-entry.md")
        self.assertIn("shop-entry", tf["use_cases"])                 # cross-reference, spec §4.7a
        self.s.configure({"sectors": ["85"]})
        r, res = self.s.sync()
        self.assertEqual({p.stem for p in (self.s.instance / "shared" / "use-cases").glob("*.md")}, {"school", "marked"})
        self.assertIn("shared/use-cases/shop-entry.md", res["removed"])
        self.s.configure({"sectors": ["99"]})
        r, res = self.s.sync()
        self.assertNotEqual(r.returncode, 0)
        self.assertTrue(any("99" in e for e in res["errors"]))

    def test_US05_exclusions(self):
        self.s.configure({"sectors": ["47"], "exclusions": ["use-cases/section-g", "trust-flows/retail-entry"]})
        self.s.sync()
        self.assertFalse((self.s.instance / "shared" / "use-cases" / "section-g.md").exists())
        self.assertFalse((self.s.instance / "shared" / "trust-flows" / "retail-entry.md").exists())
        self.assertTrue((self.s.instance / "shared" / "use-cases" / "shop-entry.md").exists())

    def test_US06_instance_status_next_to_stage(self):
        self.s.configure({"sectors": ["47"]})
        self.s.sync()
        (self.s.instance / "docs" / "scenarios" / "shop.md").write_text(
            "---\ntitle: Entry in the shop\ncentral_id: shop-entry\ninstance_status: in trial\n---\n\nVariant in the shop.\n",
            encoding="utf-8")
        self.s.apply()
        e = next(x for x in self.s.data("shared")["use-cases"] if x["id"] == "shop-entry")
        self.assertEqual((e["stage"], e["instance_status"]), ("signal", "in trial"))
        layout = (self.s.instance / "docs" / "_layouts" / "entry.html").read_text(encoding="utf-8")
        self.assertIn("Stage {% include didas.html %}", layout)
        self.assertIn("Status in this instance", layout)
        self.assertEqual(self.s.check(), [])

    def test_US07_targets_of_the_actions(self):
        self.s.configure({"actions": {"use_case": "central", "glossary": "instance", "question": "instance",
                                      "credential": "central", "change": "central", "trust_flow": "central"}})
        self.s.apply()
        a = {x["id"]: x for x in self.s.data("instance")["action_list"]}
        self.assertEqual(set(a), {"use_case", "credential", "change", "glossary", "trust_flow", "question", "test", "bug"})
        self.assertIn("DIDAS-swiss/use-case-repository/issues/new?template=use-case-candidate.yml", a["use_case"]["url"])
        self.assertIn("example-org/test-instance/issues/new?template=glossary.yml", a["glossary"]["url"])
        self.assertIn("change-entry.yml", a["change"]["url"])
        self.assertIn("new-flow.yml", a["trust_flow"]["url"])
        self.s.configure({"actions": {"credential": "instance"}})
        self.assertTrue(any("actions.credential" in e for e in self.s.check()))

    def test_US08_template_updates(self):
        self.s.apply()
        self.s.commit("configuration")
        new = self.s.tmp / "template-new"
        shutil.copytree(t.TEMPLATE, new, ignore=t.IGNORE)
        (new / "scripts" / "lib.py").write_text((new / "scripts" / "lib.py").read_text(encoding="utf-8")
                                                + "\n# new version of the template\n", encoding="utf-8")
        (new / "docs" / "index.md").write_text("template content, must not overwrite the instance\n", encoding="utf-8")
        index_before = (self.s.instance / "docs" / "index.md").read_text(encoding="utf-8")
        cfg_before = (self.s.instance / "config" / "instance.yml").read_text(encoding="utf-8")
        r = self.s.script("template_sync.py", "--template", str(new))
        self.assertIn("scripts/lib.py", r.stdout)
        self.assertIn("# new version of the template", (self.s.instance / "scripts" / "lib.py").read_text(encoding="utf-8"))
        self.assertEqual((self.s.instance / "docs" / "index.md").read_text(encoding="utf-8"), index_before)
        self.assertEqual((self.s.instance / "config" / "instance.yml").read_text(encoding="utf-8"), cfg_before)
        self.assertEqual(self.s.form("question.yml")["body"][1]["attributes"]["options"], ["Shop", "Online", "Other"])


if __name__ == "__main__":
    unittest.main()
