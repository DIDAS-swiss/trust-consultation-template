#!/usr/bin/env python3
"""Abgleich zentral zu dezentral (Ziff. 6.2a der Vorgabe).

Liest Arbeitskopien der drei zentralen Repositories und schreibt nach shared/
alle Einträge, die die Instanz betreffen:

  - Use Cases, deren Sektoren einen in config/instanz.yml gewählten Sektor
    treffen oder deren `kontexte` die Kennung der Instanz enthält;
  - die Credentials, auf die diese Use Cases verweisen;
  - die Glossarbegriffe, auf die diese Use Cases verweisen (Ziff. 6.2b: das
    Glossar führt keine Sektoren);
  - die Trust Flows der gewählten Sektoren oder mit passender Markierung.

Einträge in `ausschluesse` werden nicht übernommen. Dateien in shared/, die
keine Bedingung mehr erfüllen, werden entfernt. shared/sektoren.csv erhält die
gültigen Sektoren aus den zentralen Repositories (Ziff. 6.2).

Jede Datei trägt das Kopfstück nach Ziff. 6.1: id, titel, version, kontexte,
sektoren, quelle, geaendert; dazu art, stufe (nur Use Cases und Credentials,
schreibgeschützt nach Ziff. 6a.2), link und weitere Felder der Quelle.
Personennamen aus README-Dateien werden nicht übernommen.

  python3 scripts/sync_shared.py --use-cases DIR --trustflow DIR --glossar DIR

Ohne Angaben werden .zentral/use-cases, .zentral/trustflow und .zentral/glossar
gelesen (so legt sync-shared.yml die Arbeitskopien ab).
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

SEKTOR_FELDER = ["kennung", "ebene", "titel", "abschnitt"]


def git(dirpath, *args):
    try:
        return subprocess.run(["git", "-C", str(dirpath), *args], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def version(dirpath):
    return git(dirpath, "rev-parse", "--short=12", "HEAD") or "unbekannt"


def changed(dirpath, rel):
    return git(dirpath, "log", "-1", "--format=%cs", "--", rel) or lib.today()


def split_list(v):
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    return [x.strip() for x in re.split(r"[;,]", str(v or "")) if x.strip()]


# --- Sektoren -------------------------------------------------------------

def sectors_from_use_cases(uc):
    """Abschnitte und Abteilungen aus _data/sectors.csv des Use-Case-Repositorys."""
    out = {}
    path = uc / "_data" / "sectors.csv"
    if not path.exists():
        return out
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    parent = {r["id"]: r.get("broader") or "" for r in rows}
    for r in rows:
        if r["level"] == "section":
            out[r["notation"]] = {"kennung": r["notation"], "ebene": "abschnitt", "titel": r["label"], "abschnitt": r["notation"]}
        elif r["level"] == "division":
            sec = parent.get(r["id"], "").replace("ISIC-", "")
            out[r["notation"]] = {"kennung": r["notation"], "ebene": "abteilung", "titel": r["label"], "abschnitt": sec}
    return out


def sectors_from_trustflow(tf):
    out = {}
    path = tf / "noga-2025.yaml"
    if not path.exists():
        return out
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    for s in data.get("sections") or []:
        out[str(s["letter"])] = {"kennung": str(s["letter"]), "ebene": "abschnitt", "titel": s.get("title", ""),
                                 "abschnitt": str(s["letter"])}
    for d in data.get("divisions") or []:
        code = str(d.get("code") or d.get("division"))
        out[code] = {"kennung": code, "ebene": "abteilung", "titel": d.get("title", ""),
                     "abschnitt": str(d.get("section") or "")}
    return out


def isic_codes(values):
    """ISIC-Kennungen des Use-Case-Repositorys -> Sektor-Kennungen der Instanz.
    ISIC-L -> L, ISIC-64 -> 64, ISIC-6419 -> 64 (Klasse zählt für ihre Abteilung)."""
    out = []
    for v in split_list(values):
        n = v.replace("ISIC-", "")
        code = n if n.isalpha() else n[:2]
        if code and code not in out:
            out.append(code)
    return out


def expand(selected, table):
    """Gewählte Sektoren -> Menge, die ein Eintrag treffen muss. Eine Abteilung trifft
    sich selbst und ihren Abschnitt (ein Eintrag, der nur den Abschnitt nennt, gilt
    für alle seine Abteilungen); ein Abschnitt trifft sich und alle seine Abteilungen."""
    out = set()
    for s in selected:
        s = str(s)
        row = table.get(s)
        if not row:
            continue
        out.add(s)
        if row["ebene"] == "abteilung" and row.get("abschnitt"):
            out.add(row["abschnitt"])
        if row["ebene"] == "abschnitt":
            out |= {k for k, r in table.items() if r["ebene"] == "abteilung" and r.get("abschnitt") == s}
    return out


# --- Adapter Use-Case-Repository ------------------------------------------

def use_cases(uc, repo, website):
    """Veröffentlichte Einträge und Kandidaten der Batch-Dateien."""
    v = version(uc)
    out = {}
    for p in sorted((uc / "use-cases").glob("*.md")):
        if p.name.startswith(("_", "README")):
            continue
        fm, body = lib.read_md(p)
        rel = str(p.relative_to(uc))
        out[fm.get("id", p.stem)] = {
            "id": fm.get("id", p.stem), "titel": fm.get("title", ""), "version": v,
            "kontexte": split_list(fm.get("kontexte")), "sektoren": isic_codes(fm.get("sectors")),
            "quelle": f"{repo}:{rel}", "geaendert": str(fm.get("updated") or changed(uc, rel)),
            "art": "use-cases", "stufe": fm.get("stage") or "signal",
            "link": f"{website}use-cases/{p.stem}.html",
            "pruefstelle": fm.get("verifier") or "", "pruefstellen_frage": fm.get("verifier_question") or "",
            "evidenz": fm.get("evidence_status") or "",
            "credentials": split_list(fm.get("credentials_reused")) + split_list(fm.get("credentials_new")),
            "glossar": split_list(fm.get("glossary_terms")), "trust_flows": split_list(fm.get("trust_flows")),
            "_text": (body.split("\n## ")[1].split("\n", 1)[1].strip() if "\n## " in body else body.strip())[:1500],
        }
    for p in sorted((uc / "intake").glob("*.csv")):
        if p.name.startswith("_"):
            continue
        rel = str(p.relative_to(uc))
        datum = changed(uc, rel)
        with open(p, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                uid = (r.get("id") or "").strip()
                if not uid or uid in out:
                    continue
                out[uid] = {
                    "id": uid, "titel": r.get("title", ""), "version": v,
                    "kontexte": split_list(r.get("kontexte")), "sektoren": isic_codes(r.get("sectors")),
                    "quelle": f"{repo}:{rel}#{uid}", "geaendert": datum,
                    "art": "use-cases", "stufe": (r.get("stage") or "signal").strip(),
                    "link": f"https://github.com/{repo}/issues?q=is%3Aissue+label%3Ause-case+%22{uid}%22",
                    "pruefstelle": r.get("verifier") or "", "pruefstellen_frage": r.get("verifier_question") or "",
                    "evidenz": r.get("evidence_status") or "",
                    "credentials": split_list(r.get("credentials_reused")) + split_list(r.get("credentials_new")),
                    "glossar": split_list(r.get("glossary_terms")), "trust_flows": split_list(r.get("trust_flows")),
                    "_text": (r.get("summary_de") or r.get("summary") or "").strip(),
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
            "id": cid, "titel": fm.get("title", cid), "version": v, "kontexte": split_list(fm.get("kontexte")),
            "sektoren": [], "quelle": f"{repo}:{rel}", "geaendert": str(fm.get("updated") or changed(uc, rel)),
            "art": "credentials", "stufe": fm.get("stage") or "signal", "angebot": fm.get("supply") or "",
            "link": f"{website}credentials/{cid}.html",
            "_text": (body.split("## What it attests", 1)[1].split("\n## ", 1)[0].strip()
                      if "## What it attests" in body else ""),
        }
    return out


# --- Adapter Trust-Flow-Repository ----------------------------------------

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
            directory = fam.get("directory") or ""
            path = f"{sector}/{directory}".rstrip("/")
            out[fid] = {
                "id": fid, "titel": fam.get("title", fam["id"]), "version": v,
                "kontexte": split_list(fam.get("kontexte")), "sektoren": codes,
                "quelle": f"{repo}:{rel}#{fam['id']}", "geaendert": changed(tf, path),
                "art": "trustflow", "status_zentral": fam.get("status", ""),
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
                "id": fid, "titel": fm.get("title", fid), "version": v,
                "kontexte": split_list(fm.get("kontexte")), "sektoren": codes,
                "quelle": f"{repo}:{frel}", "geaendert": changed(tf, frel),
                "art": "trustflow", "status_zentral": fm.get("status", ""),
                "link": f"https://github.com/{repo}/blob/main/{frel}",
                "flows": [], "use_cases": split_list(fm.get("use_cases")), "_text": "",
            }
    return out


# --- Adapter Glossar --------------------------------------------------------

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
            "id": tid, "titel": names[0], "version": v, "kontexte": [], "sektoren": [],
            "quelle": f"{repo}:{rel}", "geaendert": changed(gl, rel), "art": "glossar",
            "synonyme": names[1:], "link": f"{website}#term:{tid}",
            "_text": "\n\n".join(re.sub(r"\[\[(?:ref|xref):\s*(?:[^,\]]+,\s*)?([^\]]+)\]\]", r"\1", x) for x in paras[:2]),
        }
    return out


# --- Abgleich ---------------------------------------------------------------

ZIEL = {"use-cases": "use-cases", "credentials": "use-cases/credentials", "trustflow": "trustflow", "glossar": "glossar"}


def sync(base, uc, tf, gl):
    r = lib.root(base)
    cfg = lib.load_config(base)
    z = cfg["zentral"]
    kennung = cfg["instanz"]["kennung"]
    table = {}
    table.update(sectors_from_trustflow(tf))
    table.update(sectors_from_use_cases(uc))     # Titel des Use-Case-Repositorys haben Vorrang
    shared = r / "shared"
    shared.mkdir(exist_ok=True)
    with open(shared / "sektoren.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SEKTOR_FELDER, lineterminator="\n")
        w.writeheader()
        for k in sorted(table, key=lambda k: (table[k]["ebene"] != "abschnitt", k)):
            w.writerow({x: table[k].get(x, "") for x in SEKTOR_FELDER})
    errors = lib.validate_config(cfg, base)
    if errors:
        return {"fehler": errors}
    wanted = expand(cfg.get("sektoren") or [], table)
    excluded = set(cfg.get("ausschluesse") or [])

    def hit(e):
        return (set(e["sektoren"]) & wanted) or kennung in e["kontexte"]

    ucs = {k: e for k, e in use_cases(uc, z["use_cases"]["repository"], z["use_cases"]["website"]).items()
           if hit(e) and f"use-cases/{k}" not in excluded}
    creds = {k: e for k, e in credentials(uc, z["use_cases"]["repository"], z["use_cases"]["website"],
                                           {c for e in ucs.values() for c in e["credentials"]}).items()
             if f"credentials/{k}" not in excluded}
    terms = {k: e for k, e in glossary(gl, z["glossar"]["repository"], z["glossar"]["website"],
                                       {t for e in ucs.values() for t in e["glossar"]}).items()
             if f"glossar/{k}" not in excluded}
    tfs = {k: e for k, e in trust_flows(tf, z["trustflow"]["repository"]).items()
           if hit(e) and f"trustflow/{k}" not in excluded}
    # gegenseitige Verweise Use Case <-> Trust Flow (Ziff. 4.7a), ohne Fehler bei Lücken
    for t in tfs.values():
        t["use_cases"] = sorted(set(t["use_cases"]) | {u for u, e in ucs.items()
                                                      if set(e["trust_flows"]) & set(t["flows"])})
    written = set()
    for group in (ucs, creds, terms, tfs):
        for e in group.values():
            path = shared / ZIEL[e["art"]] / f"{e['id']}.md"
            fm = {k: v for k, v in e.items() if not k.startswith("_")}
            fm["formular_aenderung"] = lib.issue_form_url(z["use_cases"]["repository"], "change-entry.yml") \
                if e["art"] in ("use-cases", "credentials") else ""
            lib.write_md(path, fm, e.get("_text") or "")
            written.add(path)
    removed = []
    for p in shared.rglob("*.md"):
        if p.name == "README.md" or p in written:
            continue
        fm, _ = lib.read_md(p)
        if fm.get("quelle"):          # nur Dateien des Abgleichs entfernen
            p.unlink()
            removed.append(str(p.relative_to(r)))
    summary = {
        "abgleich": lib.today(),
        "versionen": {"use_cases": version(uc), "trustflow": version(tf), "glossar": version(gl)},
        "anzahl": {"use-cases": len(ucs), "credentials": len(creds), "glossar": len(terms), "trustflow": len(tfs)},
        "entfernt": sorted(removed),
    }
    (shared / "abgleich.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    ap.add_argument("--use-cases", default=".zentral/use-cases")
    ap.add_argument("--trustflow", default=".zentral/trustflow")
    ap.add_argument("--glossar", default=".zentral/glossar")
    a = ap.parse_args()
    base = lib.root(a.root)
    res = sync(a.root, *(pathlib.Path(x) if pathlib.Path(x).is_absolute() else base / x
                         for x in (a.use_cases, a.trustflow, a.glossar)))
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 1 if res.get("fehler") else 0


if __name__ == "__main__":
    sys.exit(main())
