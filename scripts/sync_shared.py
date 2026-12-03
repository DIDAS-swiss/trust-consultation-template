#!/usr/bin/env python3
"""Sync from the central repositories to the instance (spec §6.2a).

Reads working copies of the three central repositories and writes to shared/
all entries that concern the instance:

  - use cases whose sectors match a sector chosen in config/instance.yml, or
    whose `contexts` contain the id of the instance;
  - the credentials these use cases refer to;
  - the glossary terms these use cases refer to (spec §6.2b: the glossary has
    no sectors);
  - the trust flows of the chosen sectors or with a matching marking.

Entries listed in `exclusions` are not copied. Files in shared/ that no longer
meet a condition are removed. shared/sectors.csv receives the valid sectors
from the central repositories (spec §6.2).

Every file carries the header of spec §6.1: id, title, version, contexts,
sectors, source, changed; plus kind, stage (use cases and credentials only,
read-only per spec §6a.2), link and further fields of the source. Names of
persons in README files are not copied.

  python3 scripts/sync_shared.py --use-cases DIR --trust-flows DIR --glossary DIR

Without arguments it reads .central/use-cases, .central/trust-flows and
.central/glossary (where sync-shared.yml places the working copies).
"""

import argparse
import csv
import json
import pathlib
import re
import subprocess
import sys

import yaml

import lib

SECTOR_FIELDS = ["code", "level", "title", "section"]


def git(dirpath, *args):
    try:
        return subprocess.run(["git", "-C", str(dirpath), *args], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def version(dirpath):
    return git(dirpath, "rev-parse", "--short=12", "HEAD") or "unknown"


def changed(dirpath, rel):
    return git(dirpath, "log", "-1", "--format=%cs", "--", rel) or lib.today()


def split_list(v):
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    return [x.strip() for x in re.split(r"[;,]", str(v or "")) if x.strip()]


# --- Sectors ----------------------------------------------------------------

def sectors_from_use_cases(uc):
    """Sections and divisions from _data/sectors.csv of the use-case repository."""
    out = {}
    path = uc / "_data" / "sectors.csv"
    if not path.exists():
        return out
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    parent = {r["id"]: r.get("broader") or "" for r in rows}
    for r in rows:
        if r["level"] == "section":
            out[r["notation"]] = {"code": r["notation"], "level": "section", "title": r["label"], "section": r["notation"]}
        elif r["level"] == "division":
            sec = parent.get(r["id"], "").replace("ISIC-", "")
            out[r["notation"]] = {"code": r["notation"], "level": "division", "title": r["label"], "section": sec}
    return out


def sectors_from_trust_flows(tf):
    out = {}
    path = tf / "noga-2025.yaml"
    if not path.exists():
        return out
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    for s in data.get("sections") or []:
        out[str(s["letter"])] = {"code": str(s["letter"]), "level": "section", "title": s.get("title", ""),
                                 "section": str(s["letter"])}
    for d in data.get("divisions") or []:
        code = str(d.get("code") or d.get("division"))
        out[code] = {"code": code, "level": "division", "title": d.get("title", ""), "section": str(d.get("section") or "")}
    return out


def isic_codes(values):
    """ISIC ids of the use-case repository -> sector codes of the instance.
    ISIC-L -> L, ISIC-64 -> 64, ISIC-6419 -> 64 (a class counts for its division)."""
    out = []
    for v in split_list(values):
        n = v.replace("ISIC-", "")
        code = n if n.isalpha() else n[:2]
        if code and code not in out:
            out.append(code)
    return out


def expand(selected, table):
    """Chosen sectors -> the set an entry must hit. A division hits itself and its
    section (an entry that names only the section applies to all its divisions);
    a section hits itself and all its divisions."""
    out = set()
    for s in selected:
        s = str(s)
        row = table.get(s)
        if not row:
            continue
        out.add(s)
        if row["level"] == "division" and row.get("section"):
            out.add(row["section"])
        if row["level"] == "section":
            out |= {k for k, r in table.items() if r["level"] == "division" and r.get("section") == s}
    return out


# --- Adapter: use-case repository -------------------------------------------

def use_cases(uc, repo, website):
    """Published entries and the candidates of the batch files."""
    v = version(uc)
    out = {}
    for p in sorted((uc / "use-cases").glob("*.md")):
        if p.name.startswith(("_", "README")):
            continue
        fm, body = lib.read_md(p)
        rel = str(p.relative_to(uc))
        out[fm.get("id", p.stem)] = {
            "id": fm.get("id", p.stem), "title": fm.get("title", ""), "version": v,
            "contexts": split_list(fm.get("contexts")), "sectors": isic_codes(fm.get("sectors")),
            "source": f"{repo}:{rel}", "changed": str(fm.get("updated") or changed(uc, rel)),
            "kind": "use-cases", "stage": fm.get("stage") or "signal",
            "link": f"{website}use-cases/{p.stem}.html",
            "verifier": fm.get("verifier") or "", "verifier_question": fm.get("verifier_question") or "",
            "evidence": fm.get("evidence_status") or "",
            "credentials": split_list(fm.get("credentials_reused")) + split_list(fm.get("credentials_new")),
            "glossary": split_list(fm.get("glossary_terms")), "trust_flows": split_list(fm.get("trust_flows")),
            "_text": (body.split("\n## ")[1].split("\n", 1)[1].strip() if "\n## " in body else body.strip())[:1500],
        }
    for p in sorted((uc / "intake").glob("*.csv")):
        if p.name.startswith("_"):
            continue
        rel = str(p.relative_to(uc))
        date = changed(uc, rel)
        with open(p, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                uid = (r.get("id") or "").strip()
                if not uid or uid in out:
                    continue
                out[uid] = {
                    "id": uid, "title": r.get("title", ""), "version": v,
                    "contexts": split_list(r.get("contexts")), "sectors": isic_codes(r.get("sectors")),
                    "source": f"{repo}:{rel}#{uid}", "changed": date,
                    "kind": "use-cases", "stage": (r.get("stage") or "signal").strip(),
                    "link": f"https://github.com/{repo}/issues?q=is%3Aissue+label%3Ause-case+%22{uid}%22",
                    "verifier": r.get("verifier") or "", "verifier_question": r.get("verifier_question") or "",
                    "evidence": r.get("evidence_status") or "",
                    "credentials": split_list(r.get("credentials_reused")) + split_list(r.get("credentials_new")),
                    "glossary": split_list(r.get("glossary_terms")), "trust_flows": split_list(r.get("trust_flows")),
                    "_text": (r.get("summary") or "").strip(),
                }
    return out


def credentials(uc, repo, website, wanted):
    v = version(uc)
    out = {}
    for cid in sorted(wanted):
        p = uc / "credentials" / f"{cid}.md"
        if not p.exists():
            continue
        fm, body = lib.read_md(p)
        rel = str(p.relative_to(uc))
        out[cid] = {
            "id": cid, "title": fm.get("title", cid), "version": v, "contexts": split_list(fm.get("contexts")),
            "sectors": [], "source": f"{repo}:{rel}", "changed": str(fm.get("updated") or changed(uc, rel)),
            "kind": "credentials", "stage": fm.get("stage") or "signal", "supply": fm.get("supply") or "",
            "link": f"{website}credentials/{cid}.html",
            "_text": (body.split("## What it attests", 1)[1].split("\n## ", 1)[0].strip()
                      if "## What it attests" in body else ""),
        }
    return out


# --- Adapter: trust flow repository ----------------------------------------

def trust_flows(tf, repo):
    v = version(tf)
    out = {}
    for sp in sorted(tf.glob("*/sector.yaml")):
        sector = sp.parent.name
        data = yaml.safe_load(sp.read_text(encoding="utf-8")) or {}
        noga = data.get("noga") or {}
        codes = [c for c in (str(noga.get("division") or ""), str(noga.get("section") or "")) if c]
        rel = str(sp.relative_to(tf))
        for fam in data.get("families") or []:
            fid = f"{sector}-{fam['id']}"
            path = f"{sector}/{fam.get('directory') or ''}".rstrip("/")
            out[fid] = {
                "id": fid, "title": fam.get("title", fam["id"]), "version": v,
                "contexts": split_list(fam.get("contexts")), "sectors": codes,
                "source": f"{repo}:{rel}#{fam['id']}", "changed": changed(tf, path),
                "kind": "trust-flows", "central_status": fam.get("status", ""),
                "link": f"https://github.com/{repo}/tree/main/{path}".replace(" ", "%20"),
                "flows": [f"{sector}/{fam['id']}/{fl['id']}" for fl in fam.get("flows") or []],
                "use_cases": split_list(fam.get("use_cases")),
                "_text": "\n".join(f"- {fl.get('title', fl['id'])}" for fl in fam.get("flows") or []),
            }
        for fp in sorted((sp.parent / "flows").glob("*.md")) if (sp.parent / "flows").exists() else []:
            fm, _ = lib.read_md(fp)
            if not fm.get("id"):
                continue
            fid = f"{sector}-{str(fm['id']).lower()}"
            frel = str(fp.relative_to(tf))
            out[fid] = {
                "id": fid, "title": fm.get("title", fid), "version": v,
                "contexts": split_list(fm.get("contexts")), "sectors": codes,
                "source": f"{repo}:{frel}", "changed": changed(tf, frel),
                "kind": "trust-flows", "central_status": fm.get("status", ""),
                "link": f"https://github.com/{repo}/blob/main/{frel}",
                "flows": [], "use_cases": split_list(fm.get("use_cases")), "_text": "",
            }
    return out


# --- Adapter: glossary --------------------------------------------------------

DEF = re.compile(r"\[\[def:\s*([^\]]+)\]\]")


def glossary(gl, repo, website, wanted):
    v = version(gl)
    out = {}
    for tid in sorted(wanted):
        p = gl / "spec" / "terms-definitions" / f"{tid}.md"
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        m = DEF.search(text)
        names = [x.strip() for x in m.group(1).split(",")] if m else [tid]
        paras = [l[1:].strip() for l in text.splitlines() if l.startswith("~")]
        rel = str(p.relative_to(gl))
        out[tid] = {
            "id": tid, "title": names[0], "version": v, "contexts": [], "sectors": [],
            "source": f"{repo}:{rel}", "changed": changed(gl, rel), "kind": "glossary",
            "synonyms": names[1:], "link": f"{website}#term:{tid}",
            "_text": "\n\n".join(re.sub(r"\[\[(?:ref|xref):\s*(?:[^,\]]+,\s*)?([^\]]+)\]\]", r"\1", x) for x in paras[:2]),
        }
    return out


# --- Sync ---------------------------------------------------------------------

TARGET = {"use-cases": "use-cases", "credentials": "use-cases/credentials", "trust-flows": "trust-flows",
          "glossary": "glossary"}


def sync(base, uc, tf, gl):
    r = lib.root(base)
    cfg = lib.load_config(base)
    c = cfg["central"]
    instance_id = cfg["instance"]["id"]
    table = {}
    table.update(sectors_from_trust_flows(tf))
    table.update(sectors_from_use_cases(uc))     # titles of the use-case repository take precedence
    shared = r / "shared"
    shared.mkdir(exist_ok=True)
    with open(shared / "sectors.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SECTOR_FIELDS, lineterminator="\n")
        w.writeheader()
        for k in sorted(table, key=lambda k: (table[k]["level"] != "section", k)):
            w.writerow({x: table[k].get(x, "") for x in SECTOR_FIELDS})
    errors = lib.validate_config(cfg, base)
    if errors:
        return {"errors": errors}
    wanted = expand(cfg.get("sectors") or [], table)
    excluded = set(cfg.get("exclusions") or [])

    def hit(e):
        return (set(e["sectors"]) & wanted) or instance_id in e["contexts"]

    ucs = {k: e for k, e in use_cases(uc, c["use_cases"]["repository"], c["use_cases"]["website"]).items()
           if hit(e) and f"use-cases/{k}" not in excluded}
    creds = {k: e for k, e in credentials(uc, c["use_cases"]["repository"], c["use_cases"]["website"],
                                           {x for e in ucs.values() for x in e["credentials"]}).items()
             if f"credentials/{k}" not in excluded}
    terms = {k: e for k, e in glossary(gl, c["glossary"]["repository"], c["glossary"]["website"],
                                       {t for e in ucs.values() for t in e["glossary"]}).items()
             if f"glossary/{k}" not in excluded}
    tfs = {k: e for k, e in trust_flows(tf, c["trust_flows"]["repository"]).items()
           if hit(e) and f"trust-flows/{k}" not in excluded}
    # cross-references use case <-> trust flow (spec §4.7a); gaps are not an error
    for t in tfs.values():
        t["use_cases"] = sorted(set(t["use_cases"]) | {u for u, e in ucs.items()
                                                      if set(e["trust_flows"]) & set(t["flows"])})
    written = set()
    for group in (ucs, creds, terms, tfs):
        for e in group.values():
            path = shared / TARGET[e["kind"]] / f"{e['id']}.md"
            fm = {k: v for k, v in e.items() if not k.startswith("_")}
            fm["change_form"] = lib.issue_form_url(c["use_cases"]["repository"], "change-entry.yml") \
                if e["kind"] in ("use-cases", "credentials") else ""
            lib.write_md(path, fm, e.get("_text") or "")
            written.add(path)
    removed = []
    for p in shared.rglob("*.md"):
        if p.name == "README.md" or p in written:
            continue
        fm, _ = lib.read_md(p)
        if fm.get("source"):          # remove only files written by the sync
            p.unlink()
            removed.append(str(p.relative_to(r)))
    summary = {
        "synced": lib.today(),
        "versions": {"use_cases": version(uc), "trust_flows": version(tf), "glossary": version(gl)},
        "count": {"use-cases": len(ucs), "credentials": len(creds), "glossary": len(terms), "trust-flows": len(tfs)},
        "removed": sorted(removed),
    }
    (shared / "sync.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    ap.add_argument("--use-cases", default=".central/use-cases")
    ap.add_argument("--trust-flows", default=".central/trust-flows")
    ap.add_argument("--glossary", default=".central/glossary")
    a = ap.parse_args()
    base = lib.root(a.root)
    res = sync(a.root, *(pathlib.Path(x) if pathlib.Path(x).is_absolute() else base / x
                         for x in (a.use_cases, a.trust_flows, a.glossary)))
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 1 if res.get("errors") else 0


if __name__ == "__main__":
    sys.exit(main())
