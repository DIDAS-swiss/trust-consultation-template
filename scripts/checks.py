#!/usr/bin/env python3
"""Checks of the instance (checks.yml, spec §7).

  python3 scripts/checks.py [--base REF] [--head-branch NAME]

  1. config/instance.yml is valid; the issue forms match the configuration.
  2. Front matter in shared/ (spec §6.1) and contributions/ is complete.
  3. The stage is read-only (spec §6a.2): contributions/ and docs/scenarios/ carry
     no field `stage`; the status of the instance is `instance_status`.
  4. shared/ changes only through the sync (spec §6.5): with --base the check rejects
     changes under shared/, except on the branch automation/sync-shared; that branch
     may change nothing but shared/.
  5. Internal links in Markdown files lead to existing files.
  6. Writing rules (spec §9): characters and phrases from scripts/writing-rules.yml.
  7. In the template only (is_template: true): no content of a host organisation (spec §1.4).

Errors end the check with exit code 1.
"""

import argparse
import fnmatch
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import lib

SYNC_BRANCH = "automation/sync-shared"
# spec §1.4: content bound to a host organisation or a use case
TEMPLATE_FORBIDDEN = ["BAG", "FOPH", "Bundesamt für Gesundheit", "Tabak", "tobacco", "Altersprüfung",
                      "alterspruefung", "age verification"]
TEMPLATE_EXCEPTIONS = ("scripts/checks.py", "harness/", ".git/")
# Options of the form change-request.yml in DIDAS-swiss/swiyu-change-requests (read 2026-12-03)
CR_ASPECTS = ("Costs for actors", "Constraints of use", "Technological hurdles", "Organisational hurdles",
              "Governance and trust framework", "Technological improvements", "Defects", "Infrastructure",
              "Law and ordinances", "Interoperability", "Documentation")
CR_SECTORS = ("Banking", "Insurance", "Health", "Pharma", "Public Sector", "Education", "Retail (eCommerce & Retail)",
              "Mobility", "Hospitality", "Industry & Manufacturing", "Digital & Telecom", "Energy & Utilities",
              "Real Estate", "Sport", "Cross-sector / all")


def files(base, patterns):
    r = lib.root(base)
    out = set()
    for p in r.rglob("*"):
        if not p.is_file() or ".git" in p.parts or "_site" in p.parts:
            continue
        rel = str(p.relative_to(r))
        if any(fnmatch.fnmatch(rel, pat) for pat in patterns):
            out.add(p)
    return sorted(out)


def check_config(base):
    import instance
    cfg = lib.load_config(base)
    errors = instance.check(cfg, base)
    if errors:
        return errors
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        (t / "config").mkdir()
        shutil.copy(lib.root(base) / "config" / "instance.yml", t / "config")
        if (lib.root(base) / "shared" / "sectors.csv").exists():
            (t / "shared").mkdir()
            shutil.copy(lib.root(base) / "shared" / "sectors.csv", t / "shared")
        instance.forms(cfg, t)
        for f in (t / ".github" / "ISSUE_TEMPLATE").iterdir():
            mine = lib.root(base) / ".github" / "ISSUE_TEMPLATE" / f.name
            if not mine.exists() or mine.read_text(encoding="utf-8") != f.read_text(encoding="utf-8"):
                errors.append(f".github/ISSUE_TEMPLATE/{f.name} does not match config/instance.yml: "
                              "run python3 scripts/instance.py forms")
    return errors


def check_front_matter(base):
    errors = []
    r = lib.root(base)
    for p in (r / "shared").rglob("*.md"):
        if p.name == "README.md":
            continue
        fm, _ = lib.read_md(p)
        rel = p.relative_to(r)
        for k in lib.REQUIRED_SHARED:
            if k not in fm:
                errors.append(f"{rel}: field '{k}' is missing (spec §6.1)")
        if fm.get("stage") and fm["stage"] not in lib.STAGES:
            errors.append(f"{rel}: stage {fm['stage']!r} is not a stage per GOVERNANCE.md of the use-case repository")
    for p in (r / "contributions").rglob("*.md"):
        if p.name == "README.md":
            continue
        fm, _ = lib.read_md(p)
        rel = p.relative_to(r)
        kind = p.parent.name
        need = {"evidence": ("id", "kind", "source", "target_stage"),
                "change-requests": lib.REQUIRED_CONTRIBUTION + ("aspect", "sectors", "affected", "outcome")}.get(
                    kind, lib.REQUIRED_CONTRIBUTION)
        for k in need:
            if not fm.get(k):
                errors.append(f"{rel}: field '{k}' is missing or empty")
        if "stage" in fm:
            errors.append(f"{rel}: field 'stage' is read-only; the stage changes in the central repository (spec §6a.2)")
        if kind == "evidence" and fm.get("target_stage") not in lib.STAGES:
            errors.append(f"{rel}: target_stage must be a stage per GOVERNANCE.md")
        if kind == "change-requests":
            if fm.get("aspect") and not str(fm["aspect"]).startswith(CR_ASPECTS):
                errors.append(f"{rel}: aspect must be one of: {', '.join(CR_ASPECTS)}")
            for s in fm.get("sectors") or []:
                if s not in CR_SECTORS:
                    errors.append(f"{rel}: sector {s!r} is not an option of the change-request form")
    for p in (r / "docs" / "scenarios").glob("*.md"):
        fm, _ = lib.read_md(p)
        if "stage" in fm:
            errors.append(f"{p.relative_to(r)}: field 'stage' is read-only; record the state of the instance in 'instance_status' (spec §6a.4)")
    return errors


def changed_paths(base, ref):
    out = subprocess.run(["git", "-C", str(lib.root(base)), "diff", "--name-only", f"{ref}...HEAD"],
                         capture_output=True, text=True)
    if out.returncode:
        out = subprocess.run(["git", "-C", str(lib.root(base)), "diff", "--name-only", ref, "HEAD"],
                             capture_output=True, text=True, check=True)
    return [x for x in out.stdout.splitlines() if x]


def check_shared_protection(base, ref, branch):
    errors = []
    paths = changed_paths(base, ref)
    in_shared = [p for p in paths if p.startswith("shared/")]
    if branch == SYNC_BRANCH:
        other = [p for p in paths if not p.startswith(("shared/", ".github/ISSUE_TEMPLATE/"))]
        if other:
            errors.append(f"The sync may change only shared/ and the issue forms, but changes: {', '.join(other)}")
    elif in_shared:
        errors.append("shared/ changes only through the sync (spec §6.5); changed: " + ", ".join(in_shared)
                      + ". Changes to central entries belong in contributions/ or in the central repository.")
    return errors


LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")


def check_links(base):
    errors = []
    r = lib.root(base)
    docs = (r / "docs").resolve()
    for p in files(base, ["*.md", "docs/**/*.md", "templates/*.md", "contributions/**/*.md"]):
        if "entries" in p.parts or p.parent == r / "docs" / "templates":
            continue                     # generated
        for target in LINK.findall(p.read_text(encoding="utf-8")):
            if re.match(r"^[a-z]+:", target) or target.startswith(("{{", "/")):
                continue
            t = (p.parent / target).resolve()
            alt = t.with_suffix(".md") if t.suffix == ".html" else t
            # docs/templates/ and docs/entries/ are generated by the build from templates/ and shared/
            if alt.is_relative_to(docs / "templates"):
                alt = r / "templates" / alt.name
            if alt.is_relative_to(docs / "entries"):
                continue
            if not (t.exists() or alt.exists()):
                errors.append(f"{p.relative_to(r)}: link to {target} leads nowhere")
    return errors


def check_writing(base):
    errors = []
    rules = lib.yaml.safe_load((lib.root(base) / "scripts" / "writing-rules.yml").read_text(encoding="utf-8"))
    for p in files(base, rules["paths"]):
        rel = str(p.relative_to(lib.root(base)))
        text = p.read_text(encoding="utf-8")
        for z in rules["characters"]:          # a character quoted in guillemets is allowed
            text = text.replace(f"«{z}»", "")
        low = text.lower()
        for z in rules["characters"]:
            if z in text:
                errors.append(f"{rel}: character '{z}' (Swiss spelling, spec §9.2)")
        for w in rules["phrases"]:
            if re.search(r"\b" + re.escape(w.lower()) + r"\b", low):
                errors.append(f"{rel}: phrase '{w}' (spec §9.3)")
    return errors


def check_template_purity(base):
    cfg = lib.load_config(base)
    if not cfg.get("is_template"):
        return []
    errors = []
    r = lib.root(base)
    for p in files(base, ["*"]):
        rel = str(p.relative_to(r))
        if rel.startswith(TEMPLATE_EXCEPTIONS) or p.suffix in (".png", ".jpg", ".svg", ".ico", ".webp"):
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        for w in TEMPLATE_FORBIDDEN:
            if re.search(r"\b" + re.escape(w) + r"\b", text, re.I if w.islower() else 0):
                errors.append(f"{rel}: '{w}' belongs in an instance, not in the template (spec §1.4)")
    return errors


def run(base=None, ref=None, branch=None):
    errors = []
    errors += check_config(base)
    errors += check_front_matter(base)
    if ref:
        errors += check_shared_protection(base, ref, branch or "")
    errors += check_links(base)
    errors += check_writing(base)
    errors += check_template_purity(base)
    return errors


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    ap.add_argument("--base", help="base of a pull request, e.g. origin/main")
    ap.add_argument("--head-branch", default=os.environ.get("GITHUB_HEAD_REF", ""))
    a = ap.parse_args()
    errors = run(a.root, a.base, a.head_branch)
    for e in errors:
        print(f"::error::{e}")
    print(f"{len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
