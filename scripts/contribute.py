#!/usr/bin/env python3
"""Abgleich dezentral zu zentral (Ziff. 6.3 und 6a.3 der Vorgabe).

Reicht die Dateien unter beitraege/ bei den zentralen Repositories ein:

  beitraege/use-cases/*.md  -> Pull Request im Use-Case-Repository mit der
                               vorgemerkten Batch-Datei intake/_beitrag-<instanz>.csv
                               (Dateien mit «_» erzeugen dort erst nach Freigabe
                               durch die Kuratoren ein Issue)
  beitraege/glossar/*.md    -> Pull Request im Glossar mit spec/terms-definitions/<id>.md
  beitraege/trustflow/*.md  -> Pull Request im Trust-Flow-Repository mit
                               <sektor>/flows/<id>.md oder beitraege/<instanz>/<id>.md
  beitraege/evidenz/*.md    -> Issue «Change to an entry» im Use-Case-Repository

Je zentrales Repository gibt es einen Zweig beitrag/<instanz> und einen offenen
Pull Request; ein neuer Lauf aktualisiert beide. Jede Datei nennt die Instanz
im Feld `quelle`.

  python3 scripts/contribute.py --plan         nur planen (Standard ohne Token)
  GH_TOKEN=... python3 scripts/contribute.py   einreichen
"""

import argparse
import base64
import csv
import io
import json
import os
import sys
import urllib.error
import urllib.request

import lib

API = "https://api.github.com"
BATCH_SPALTEN = ["id", "title", "stage", "sectors", "proposed_by", "summary", "outcome", "verifier",
                 "verifier_question", "credentials", "sources", "evidence_status", "kontexte", "review_notes"]


def beitraege(base=None):
    out = {"use-cases": [], "glossar": [], "trustflow": [], "evidenz": []}
    root = lib.root(base) / "beitraege"
    for art in out:
        for p in sorted((root / art).glob("*.md")):
            if p.name == "README.md":
                continue
            fm, body = lib.read_md(p)
            out[art].append((p, fm, body.strip()))
    return out


def batch_csv(items, cfg):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=BATCH_SPALTEN, lineterminator="\n")
    w.writeheader()
    for _, fm, body in items:
        w.writerow({
            "id": fm["id"], "title": fm.get("titel", ""), "stage": "signal",
            "sectors": "; ".join(f"ISIC-{s}" for s in fm.get("sektoren") or []),
            "proposed_by": cfg["traegerorganisation"]["name"], "summary": body,
            "outcome": "; ".join(fm.get("fakten") or []), "verifier": fm.get("pruefstelle", ""),
            "verifier_question": fm.get("pruefstellen_frage", ""), "credentials": fm.get("credentials", ""),
            "sources": " || ".join(fm.get("quellen") or []), "evidence_status": "hypothesis",
            "kontexte": cfg["instanz"]["kennung"],
            "review_notes": f"Beitrag aus der Instanz {cfg['instanz']['repository']}, {fm.get('quelle', '')}",
        })
    return buf.getvalue()


def glossar_datei(fm, body, cfg):
    quellen = "\n\n".join(f"~ Source: {q}" for q in fm.get("quellen") or [])
    return (f"[[def: {fm.get('titel', fm['id'])}]]\n\n~ {body}\n\n{quellen}\n\n"
            f"~ Contributed from {cfg['instanz']['repository']} ({fm.get('quelle', '')}).\n")


def trustflow_pfad(fm, sektor_verzeichnisse, kennung):
    for s in fm.get("sektoren") or []:
        if str(s) in sektor_verzeichnisse:
            return f"{sektor_verzeichnisse[str(s)]}/flows/{fm['id']}.md"
    return f"beitraege/{kennung}/{fm['id']}.md"


def plan(base=None, sektor_verzeichnisse=None):
    cfg = lib.load_config(base)
    z = cfg["zentral"]
    k = cfg["instanz"]["kennung"]
    b = beitraege(base)
    actions = []
    titel = f"Beiträge aus {cfg['traegerorganisation']['name']} ({k})"
    text = (f"Beiträge aus der Instanz [{cfg['instanz']['repository']}](https://github.com/{cfg['instanz']['repository']}), "
            "erzeugt von contribute.yml. Jede Datei nennt im Feld `quelle` das Issue der Instanz.")
    if b["use-cases"]:
        actions.append({"art": "pull_request", "repo": z["use_cases"]["repository"], "zweig": f"beitrag/{k}",
                        "titel": titel, "text": text,
                        "dateien": {f"intake/_beitrag-{k}.csv": batch_csv(b["use-cases"], cfg)}})
    if b["glossar"]:
        actions.append({"art": "pull_request", "repo": z["glossar"]["repository"], "zweig": f"beitrag/{k}",
                        "titel": titel, "text": text,
                        "dateien": {f"spec/terms-definitions/{fm['id']}.md": glossar_datei(fm, body, cfg)
                                    for _, fm, body in b["glossar"]}})
    if b["trustflow"]:
        sv = sektor_verzeichnisse or {}
        files = {}
        for p, fm, body in b["trustflow"]:
            head = {kk: v for kk, v in fm.items() if kk not in ("art",)}
            buf = io.StringIO()
            lib.yaml.safe_dump(head, buf, allow_unicode=True, sort_keys=False)
            files[trustflow_pfad(fm, sv, k)] = f"---\n{buf.getvalue()}---\n\n{body}\n"
        actions.append({"art": "pull_request", "repo": z["trustflow"]["repository"], "zweig": f"beitrag/{k}",
                        "titel": titel, "text": text, "dateien": files})
    for p, fm, body in b["evidenz"]:
        actions.append({"art": "issue", "repo": z["use_cases"]["repository"], "vorlage": "change-entry.yml",
                        "titel": f"[Change] {fm['id']}: stage {fm.get('ziel_stufe', '')} ({k})",
                        "marke": f"<!-- beitrag-evidenz {k}/{p.name} -->",
                        "felder": {"entry": fm["id"], "ziel_stufe": fm.get("ziel_stufe", ""),
                                   "nachweise": fm.get("nachweise") or [], "text": body,
                                   "quelle": fm.get("quelle", "")}})
    return actions


def evidenz_text(a):
    """Issue-Text in den Feldern des Formulars «Change to an entry» des Use-Case-Repositorys."""
    f = a["felder"]
    nachweise = "\n".join(f"- {n}" for n in f["nachweise"]) or "- (keine)"
    return (f"### Entry\n\n{f['entry']}\n\n### Kind of change\n\nStage transition\n\n"
            f"### Proposed stage (stage transitions only)\n\n{f['ziel_stufe']}\n\n"
            f"### Proposed change\n\nAufstieg auf die Stufe `{f['ziel_stufe']}` nach GOVERNANCE.md, "
            f"beantragt aus der Instanz ({f['quelle']}).\n\n"
            f"### Evidence and sources\n\n{f['text']}\n\n{nachweise}\n\n{a['marke']}")


class GitHub:
    def __init__(self, token):
        self.token = token

    def api(self, method, path, body=None):
        req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                     headers={"Authorization": f"Bearer {self.token}", "Accept": "application/vnd.github+json",
                                              "User-Agent": "trust-consultation-template contribute"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read() or b"null")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            raise


def execute(actions, gh, log=print):
    done = []
    for a in actions:
        repo = a["repo"]
        if a["art"] == "issue":
            found = gh.api("GET", f"/search/issues?q=repo:{repo}+is:issue+in:body+%22{a['marke'].split()[1]}%22") or {}
            if found.get("total_count"):
                log(f"Issue besteht: {found['items'][0]['html_url']}")
                continue
            r = gh.api("POST", f"/repos/{repo}/issues", {"title": a["titel"], "body": evidenz_text(a), "labels": ["change"]})
            done.append(r.get("html_url"))
            continue
        default = gh.api("GET", f"/repos/{repo}")["default_branch"]
        head = gh.api("GET", f"/repos/{repo}/git/ref/heads/{default}")["object"]["sha"]
        if gh.api("GET", f"/repos/{repo}/git/ref/heads/{a['zweig']}") is None:
            gh.api("POST", f"/repos/{repo}/git/refs", {"ref": f"refs/heads/{a['zweig']}", "sha": head})
        for path, content in a["dateien"].items():
            cur = gh.api("GET", f"/repos/{repo}/contents/{path}?ref={a['zweig']}")
            body = {"message": f"Beitrag: {path}", "branch": a["zweig"],
                    "content": base64.b64encode(content.encode()).decode()}
            if cur and cur.get("sha"):
                if base64.b64decode(cur.get("content", "")).decode(errors="ignore") == content:
                    continue
                body["sha"] = cur["sha"]
            gh.api("PUT", f"/repos/{repo}/contents/{path}", body)
        owner = repo.split("/")[0]
        pulls = gh.api("GET", f"/repos/{repo}/pulls?state=open&head={owner}:{a['zweig']}") or []
        if pulls:
            done.append(pulls[0]["html_url"])
        else:
            r = gh.api("POST", f"/repos/{repo}/pulls", {"title": a["titel"], "body": a["text"],
                                                       "head": a["zweig"], "base": default})
            done.append(r.get("html_url"))
    return done


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--trustflow", default=".zentral/trustflow", help="Arbeitskopie für die Sektor-Verzeichnisse")
    a = ap.parse_args()
    tf = lib.root(a.root) / a.trustflow
    sv = {}
    for sp in tf.glob("*/sector.yaml") if tf.exists() else []:
        d = lib.yaml.safe_load(sp.read_text(encoding="utf-8")) or {}
        if (d.get("noga") or {}).get("division"):
            sv[str(d["noga"]["division"])] = sp.parent.name
    actions = plan(a.root, sv)
    token = os.environ.get("GH_TOKEN")
    if a.plan or not token:
        print(json.dumps(actions, ensure_ascii=False, indent=1))
        return 0
    for url in execute(actions, GitHub(token)):
        print(url)
    return 0


if __name__ == "__main__":
    sys.exit(main())
