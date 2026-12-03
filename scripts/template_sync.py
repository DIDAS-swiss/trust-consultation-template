#!/usr/bin/env python3
"""Take over changes of the template into an instance (spec §1.7, template-sync.yml).

.github/template-files.txt lists the paths owned by the template (workflows,
tools, layout, checks). Only these are copied from a working copy of the
template; configuration, content, shared/ and contributions/ of the instance
stay unchanged. The issue forms are then regenerated from the instance's
configuration. The workflow opens a pull request.

  python3 scripts/template_sync.py --template .template
"""

import argparse
import fnmatch
import pathlib
import shutil
import sys

import lib

MANIFEST = ".github/template-files.txt"


def patterns(path):
    return [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def owned(root, pats):
    out = set()
    for p in root.rglob("*"):
        if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts:
            rel = str(p.relative_to(root))
            if any(fnmatch.fnmatch(rel, pat) for pat in pats):
                out.add(rel)
    return out


def sync(instance_root, template_root):
    instance_root, template_root = pathlib.Path(instance_root), pathlib.Path(template_root)
    pats = patterns(template_root / MANIFEST)
    src, dst = owned(template_root, pats), owned(instance_root, pats)
    changed, removed = [], []
    for rel in sorted(src):
        a, b = template_root / rel, instance_root / rel
        if not b.exists() or a.read_bytes() != b.read_bytes():
            b.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(a, b)
            changed.append(rel)
    for rel in sorted(dst - src):
        (instance_root / rel).unlink()
        removed.append(rel)
    import instance
    instance.forms(lib.load_config(instance_root), instance_root)
    return {"changed": changed, "removed": removed}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    ap.add_argument("--template", default=".template")
    a = ap.parse_args()
    root = lib.root(a.root)
    t = pathlib.Path(a.template)
    print(sync(root, t if t.is_absolute() else root / t))
    return 0


if __name__ == "__main__":
    sys.exit(main())
