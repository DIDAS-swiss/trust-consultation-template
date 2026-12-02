#!/usr/bin/env python3
"""Änderungen der Vorlage in eine Instanz übernehmen (Ziff. 1.7, template-sync.yml).

Die Datei .github/vorlage-dateien.txt nennt die Pfade, die der Vorlage gehören
(Workflows, Werkzeuge, Layout, Prüfung). Nur diese werden aus einer
Arbeitskopie der Vorlage übernommen; Konfiguration, Inhalte, shared/ und
beitraege/ der Instanz bleiben unverändert. Danach werden die Formulare aus der
Konfiguration der Instanz neu erzeugt. Der Workflow eröffnet einen Pull Request.

  python3 scripts/template_sync.py --vorlage .vorlage
"""

import argparse
import fnmatch
import pathlib
import shutil
import sys

import lib

MANIFEST = ".github/vorlage-dateien.txt"


def patterns(path):
    return [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def owned(root, pats):
    out = set()
    for p in root.rglob("*"):
        if p.is_file() and ".git" not in p.parts:
            rel = str(p.relative_to(root))
            if any(fnmatch.fnmatch(rel, pat) for pat in pats):
                out.add(rel)
    return out


def sync(instanz, vorlage):
    instanz, vorlage = pathlib.Path(instanz), pathlib.Path(vorlage)
    pats = patterns(vorlage / MANIFEST)
    src, dst = owned(vorlage, pats), owned(instanz, pats)
    changed, removed = [], []
    for rel in sorted(src):
        a, b = vorlage / rel, instanz / rel
        if not b.exists() or a.read_bytes() != b.read_bytes():
            b.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(a, b)
            changed.append(rel)
    for rel in sorted(dst - src):
        (instanz / rel).unlink()
        removed.append(rel)
    import instanz as inst
    inst.forms(lib.load_config(instanz), instanz)
    return {"geaendert": changed, "entfernt": removed}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    ap.add_argument("--vorlage", default=".vorlage")
    a = ap.parse_args()
    root = lib.root(a.root)
    v = pathlib.Path(a.vorlage)
    res = sync(root, v if v.is_absolute() else root / v)
    print(res)
    return 0


if __name__ == "__main__":
    sys.exit(main())
