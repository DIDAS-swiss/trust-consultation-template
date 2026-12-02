#!/usr/bin/env python3
"""Konfiguration anwenden: prüfen, Formulare schreiben, Website-Daten erzeugen.

  python3 scripts/instanz.py check   config/instanz.yml prüfen
  python3 scripts/instanz.py forms   .github/ISSUE_TEMPLATE/*.yml aus der Konfiguration schreiben
  python3 scripts/instanz.py build   Daten und Seiten für Jekyll unter docs/ erzeugen

«build» schreibt nur in Pfade, die .gitignore ausschliesst (docs/_data/gen_*.json,
docs/eintraege/, docs/vorlagen/). Die Website liest Konfiguration, shared/,
docs/anwendungsfaelle/ und vorlagen/ daraus (Ziff. 4.2, 4.5, 6a.5).
"""

import json
import pathlib
import shutil
import sys

import yaml

import formulare
import lib


def check(cfg, base=None):
    errors = lib.validate_config(cfg, base)
    lokal = {a: f for a, _, f, _ in formulare.AKTIONEN}
    for a, ziel in (cfg.get("aktionen") or {}).items():
        if ziel == "instanz" and not lokal.get(a):
            errors.append(f"config/instanz.yml: aktionen.{a} hat kein Formular in der Instanz; nur «zentral» ist möglich")
    return errors


def forms(cfg, base=None):
    d = lib.root(base) / ".github" / "ISSUE_TEMPLATE"
    d.mkdir(parents=True, exist_ok=True)
    written = []
    for datei, name, beschreibung, praefix, label, felder in formulare.FORMULARE:
        spec = formulare.form(datei, name, beschreibung, praefix, label, felder,
                              [str(x) for x in cfg["anwendungsfaelle"]])
        text = ("# Erzeugt von scripts/instanz.py forms aus config/instanz.yml. Nicht von Hand ändern.\n"
                + yaml.safe_dump(spec, allow_unicode=True, sort_keys=False, width=1000))
        (d / datei).write_text(text, encoding="utf-8")
        written.append(datei)
    z = cfg["zentral"]
    links = [
        {"name": "Use-Case-Repository: Use-case candidate",
         "url": lib.issue_form_url(z["use_cases"]["repository"], "use-case-candidate.yml"),
         "about": "Use Case direkt im zentralen Katalog erfassen."},
        {"name": "Use-Case-Repository: Credential need / supply signal",
         "url": lib.issue_form_url(z["use_cases"]["repository"], "credential-signal.yml"),
         "about": "Bedarf oder Angebot eines Credentials melden."},
        {"name": "Use-Case-Repository: Change to an entry",
         "url": lib.issue_form_url(z["use_cases"]["repository"], "change-entry.yml"),
         "about": "Bestehenden Eintrag ändern oder Aufstieg der Stufe beantragen."},
        {"name": "DIDAS-Glossar: New term",
         "url": lib.issue_form_url(z["glossar"]["repository"], "new-term.yml"),
         "about": "Begriff direkt im zentralen Glossar vorschlagen."},
        {"name": "Trust-Flow-Repository: New flow",
         "url": lib.issue_form_url(z["trustflow"]["repository"], "new-flow.yml"),
         "about": "Trust Flow vorschlagen oder ändern."},
    ]
    (d / "config.yml").write_text(
        "# Erzeugt von scripts/instanz.py forms aus config/instanz.yml. Nicht von Hand ändern.\n"
        + yaml.safe_dump({"blank_issues_enabled": False, "contact_links": links},
                         allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    return written + ["config.yml"]


def aktionen(cfg):
    inst = cfg["instanz"]["repository"]
    out = []
    for key, label, lokal, zentral in formulare.AKTIONEN:
        ziel = cfg["aktionen"][key]
        if ziel == "instanz":
            url = lib.issue_form_url(inst, lokal)
        else:
            repo = cfg["zentral"][zentral[0]]["repository"]
            url = lib.issue_form_url(repo, zentral[1])
        out.append({"id": key, "label": label, "ziel": ziel, "url": url})
    for key, label, lokal in formulare.AKTIONEN_FEST:
        out.append({"id": key, "label": label, "ziel": "instanz", "url": lib.issue_form_url(inst, lokal)})
    return out


def shared_entries(base=None):
    out = {"use-cases": [], "credentials": [], "trustflow": [], "glossar": []}
    for art_dir in sorted((lib.root(base) / "shared").iterdir()) if (lib.root(base) / "shared").exists() else []:
        if not art_dir.is_dir():
            continue
        for p in sorted(art_dir.rglob("*.md")):
            if p.name == "README.md":
                continue
            fm, body = lib.read_md(p)
            art = fm.get("art") or art_dir.name
            out.setdefault(art, []).append(dict(fm, pfad=str(p.relative_to(lib.root(base))), text=body.strip()))
    return out


def build(cfg, base=None):
    r = lib.root(base)
    docs = r / "docs"
    data = docs / "_data"
    data.mkdir(parents=True, exist_ok=True)
    for gen in (docs / "eintraege", docs / "vorlagen"):
        if gen.exists():
            shutil.rmtree(gen)
    shared = shared_entries(base)
    status = {}
    for p in sorted((docs / "anwendungsfaelle").glob("*.md")):
        if p.name in ("index.md", "README.md"):
            continue
        fm, _ = lib.read_md(p)
        if fm.get("zentral_id"):
            status[fm["zentral_id"]] = {"status_instanz": fm.get("status_instanz", ""), "seite": p.stem}
    for art, rows in shared.items():
        for e in rows:
            e["status_instanz"] = status.get(e.get("id"), {}).get("status_instanz", "")
            e["seite"] = f"eintraege/{art}/{e['id']}.html"
            lib.write_md(docs / "eintraege" / art / f"{e['id']}.md",
                         {"layout": "eintrag", "title": e.get("titel"), "art": art, "eintrag_id": e["id"]},
                         e["text"])
    vorlagen = []
    for p in sorted((r / "vorlagen").glob("*.md")):
        fm, body = lib.read_md(p)
        title = next((l[2:].strip() for l in body.splitlines() if l.startswith("# ")), p.stem)
        lib.write_md(docs / "vorlagen" / p.name, {"layout": "default", "title": title}, body)
        vorlagen.append({"name": p.stem, "titel": title, "seite": f"vorlagen/{p.stem}.html",
                         "quelle": lib.github_url(cfg["instanz"]["repository"], f"vorlagen/{p.name}")})
    inst = dict(cfg)
    inst["aktionen_liste"] = aktionen(cfg)
    inst["sektoren_titel"] = [lib.sector_table(base).get(str(s), {"abteilung": s}) for s in cfg.get("sektoren") or []]
    (data / "gen_instanz.json").write_text(json.dumps(inst, ensure_ascii=False, indent=1), encoding="utf-8")
    (data / "gen_shared.json").write_text(json.dumps(shared, ensure_ascii=False, indent=1), encoding="utf-8")
    (data / "gen_vorlagen.json").write_text(json.dumps(vorlagen, ensure_ascii=False, indent=1), encoding="utf-8")
    # Logo und Farben: das Logo aus config wird unter einem festen Pfad bereitgestellt
    logo = cfg["traegerorganisation"].get("logo")
    if logo and (r / logo).exists():
        (docs / "assets").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(r / logo, docs / "assets" / ("logo" + pathlib.Path(logo).suffix))
    return {"eintraege": sum(len(v) for v in shared.values()), "vorlagen": len(vorlagen)}


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "check"
    base = argv[2] if len(argv) > 2 else None
    cfg = lib.load_config(base)
    errors = check(cfg, base)
    for e in errors:
        print(f"::error::{e}")
    if errors:
        return 1
    if cmd == "forms":
        print("geschrieben:", ", ".join(forms(cfg, base)))
    elif cmd == "build":
        print(build(cfg, base))
    elif cmd != "check":
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
