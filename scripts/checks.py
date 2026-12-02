#!/usr/bin/env python3
"""Prüfungen der Instanz (checks.yml, Kapitel 7 der Vorgabe).

  python3 scripts/checks.py [--base REF] [--head-branch NAME]

  1. config/instanz.yml ist gültig, die Formulare entsprechen der Konfiguration.
  2. Front Matter in shared/ (Ziff. 6.1) und beitraege/ ist vollständig.
  3. Die Stufe ist schreibgeschützt (Ziff. 6a.2): beitraege/ und
     docs/anwendungsfaelle/ führen kein Feld `stufe`; der Status der Instanz
     steht in `status_instanz`.
  4. shared/ wird nur durch den Abgleich geändert (Ziff. 6.5): mit --base lehnt die
     Prüfung Änderungen unter shared/ ab, ausser im Zweig automation/sync-shared;
     dieser Zweig darf nur shared/ ändern.
  5. Interne Links in Markdown-Dateien führen auf vorhandene Dateien.
  6. Schreibregeln (Kapitel 9): Zeichen und Wendungen aus scripts/schreibregeln.yml.
  7. Nur in der Vorlage (ist_vorlage: true): keine Inhalte einer Trägerorganisation (Ziff. 1.4).

Fehler beenden die Prüfung mit Code 1.
"""

import argparse
import fnmatch
import os
import re
import subprocess
import sys
import tempfile

import lib

SYNC_ZWEIG = "automation/sync-shared"
# Ziff. 1.4: Inhalte, die an eine Trägerorganisation oder einen Anwendungsfall gebunden sind
VERBOTEN_IN_VORLAGE = ["BAG", "Bundesamt für Gesundheit", "Tabak", "Altersprüfung", "alterspruefung"]
VORLAGE_AUSNAHMEN = ("scripts/checks.py", "harness/", ".git/")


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
    import instanz
    cfg = lib.load_config(base)
    errors = instanz.check(cfg, base)
    if errors:
        return errors
    with tempfile.TemporaryDirectory() as tmp:
        import pathlib
        import shutil
        t = pathlib.Path(tmp)
        (t / "config").mkdir()
        shutil.copy(lib.root(base) / "config" / "instanz.yml", t / "config")
        instanz.forms(cfg, t)
        for f in (t / ".github" / "ISSUE_TEMPLATE").iterdir():
            mine = lib.root(base) / ".github" / "ISSUE_TEMPLATE" / f.name
            if not mine.exists() or mine.read_text(encoding="utf-8") != f.read_text(encoding="utf-8"):
                errors.append(f".github/ISSUE_TEMPLATE/{f.name} entspricht nicht config/instanz.yml: "
                              "python3 scripts/instanz.py forms ausführen")
    return errors


def check_front_matter(base):
    errors = []
    r = lib.root(base)
    for p in (r / "shared").rglob("*.md"):
        if p.name == "README.md":
            continue
        fm, _ = lib.read_md(p)
        rel = p.relative_to(r)
        for k in lib.PFLICHT_SHARED:
            if k not in fm:
                errors.append(f"{rel}: Feld «{k}» fehlt (Ziff. 6.1)")
        if fm.get("stufe") and fm["stufe"] not in lib.STUFEN:
            errors.append(f"{rel}: Stufe {fm['stufe']!r} ist keine Stufe nach GOVERNANCE.md des Use-Case-Repositorys")
    for p in (r / "beitraege").rglob("*.md"):
        if p.name == "README.md":
            continue
        fm, _ = lib.read_md(p)
        rel = p.relative_to(r)
        need = ("id", "art", "quelle", "ziel_stufe") if p.parent.name == "evidenz" else lib.PFLICHT_BEITRAG
        for k in need:
            if k not in fm:
                errors.append(f"{rel}: Feld «{k}» fehlt")
        if "stufe" in fm:
            errors.append(f"{rel}: Feld «stufe» ist schreibgeschützt; die Stufe wird im zentralen Repository geändert (Ziff. 6a.2)")
        if p.parent.name == "evidenz" and fm.get("ziel_stufe") not in lib.STUFEN:
            errors.append(f"{rel}: ziel_stufe muss eine Stufe nach GOVERNANCE.md sein")
    for p in (r / "docs" / "anwendungsfaelle").glob("*.md"):
        fm, _ = lib.read_md(p)
        if "stufe" in fm:
            errors.append(f"{p.relative_to(r)}: Feld «stufe» ist schreibgeschützt; den Stand der Instanz in «status_instanz» führen (Ziff. 6a.4)")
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
    if branch == SYNC_ZWEIG:
        other = [p for p in paths if not p.startswith("shared/")]
        if other:
            errors.append(f"Der Abgleich darf nur shared/ ändern, ändert aber: {', '.join(other)}")
    elif in_shared:
        errors.append("shared/ wird nur durch den Abgleich geändert (Ziff. 6.5); geändert: " + ", ".join(in_shared)
                      + ". Änderungen an zentralen Einträgen gehören in beitraege/ oder in das zentrale Repository.")
    return errors


LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")


def check_links(base):
    errors = []
    r = lib.root(base)
    for p in files(base, ["*.md", "docs/**/*.md", "vorlagen/*.md", "beitraege/**/*.md"]):
        if "eintraege" in p.parts or p.parent == r / "docs" / "vorlagen":
            continue                     # erzeugt
        for target in LINK.findall(p.read_text(encoding="utf-8")):
            if re.match(r"^[a-z]+:", target) or target.startswith(("{{", "/")):
                continue
            t = (p.parent / target).resolve()
            alt = t.with_suffix(".md") if t.suffix == ".html" else t
            docs = (r / "docs").resolve()
            # docs/vorlagen/ und docs/eintraege/ entstehen erst beim Build aus vorlagen/ und shared/
            if alt.is_relative_to(docs / "vorlagen"):
                alt = r / "vorlagen" / alt.name
            if alt.is_relative_to(docs / "eintraege"):
                continue
            if not (t.exists() or alt.exists()):
                errors.append(f"{p.relative_to(r)}: Link auf {target} führt ins Leere")
    return errors


def check_writing(base):
    errors = []
    rules = lib.yaml.safe_load((lib.root(base) / "scripts" / "schreibregeln.yml").read_text(encoding="utf-8"))
    for p in files(base, rules["pfade"]):
        rel = str(p.relative_to(lib.root(base)))
        if rel.startswith("planung/"):
            continue
        text = p.read_text(encoding="utf-8")
        for z in rules["zeichen"]:          # ein in Guillemets zitiertes Zeichen ist erlaubt
            text = text.replace(f"«{z}»", "")
        low = text.lower()
        for z in rules["zeichen"]:
            if z in text:
                errors.append(f"{rel}: Zeichen «{z}» (Schweizer Rechtschreibung, Ziff. 9.2)")
        for w in rules["wendungen"]:
            if re.search(r"\b" + re.escape(w.lower()) + r"\b", low):
                errors.append(f"{rel}: Wendung «{w}» (Ziff. 9.3)")
    return errors


def check_template_purity(base):
    cfg = lib.load_config(base)
    if not cfg.get("ist_vorlage"):
        return []
    errors = []
    r = lib.root(base)
    for p in files(base, ["*"]):
        rel = str(p.relative_to(r))
        if rel.startswith(VORLAGE_AUSNAHMEN) or p.suffix in (".png", ".jpg", ".svg", ".ico"):
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        for w in VERBOTEN_IN_VORLAGE:
            if re.search(r"\b" + re.escape(w) + r"\b", text):
                errors.append(f"{rel}: «{w}» gehört in eine Instanz, nicht in die Vorlage (Ziff. 1.4)")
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
    ap.add_argument("--base", help="Vergleichsstand eines Pull Requests, z. B. origin/main")
    ap.add_argument("--head-branch", default=os.environ.get("GITHUB_HEAD_REF", ""))
    a = ap.parse_args()
    errors = run(a.root, a.base, a.head_branch)
    for e in errors:
        print(f"::error::{e}")
    print(f"{len(errors)} Fehler")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
