#!/usr/bin/env python3
"""Ein angenommenes Use-Case- oder Glossar-Issue als Datei unter beitraege/ ablegen (Ziff. 5.4).

Der Workflow issue-to-beitrag.yml ruft das Skript auf, wenn die
Trägerorganisation einem Issue mit Label `use-case` oder `glossar` das Label
`angenommen` gibt. Das Skript liest die Felder des Formulars aus dem
Issue-Text und schreibt beitraege/use-cases/<id>.md bzw. beitraege/glossar/<id>.md.
Der Workflow eröffnet damit einen Pull Request in der Instanz; nach dem Merge
reicht contribute.yml den Beitrag beim zentralen Repository ein (Ziff. 6.3).

  python3 scripts/issue_to_beitrag.py issue.json
"""

import json
import re
import sys
import unicodedata

import formulare
import lib

NO_RESPONSE = "_No response_"


def slug(text):
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("Ä", "ae"), ("Ö", "oe"), ("Ü", "ue")):
        text = text.replace(a, b)
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", t)).strip("-")[:60] or "beitrag"


def parse(body, form_file):
    """{feld-id: text} aus einem Issue-Text, der mit dem Formular erzeugt wurde."""
    spec = next(f for f in formulare.FORMULARE if f[0] == form_file)
    labels = {"Anwendungsfall": "anwendungsfall"}
    labels.update({f["attributes"]["label"]: f["id"] for f in spec[5]})
    out, cur, buf = {}, None, []
    for line in (body or "").splitlines():
        m = re.match(r"^### (.+?)\s*$", line)
        if m and m.group(1) in labels:
            if cur:
                out[cur] = "\n".join(buf).strip()
            cur, buf = labels[m.group(1)], []
        elif cur:
            buf.append(line)
    if cur:
        out[cur] = "\n".join(buf).strip()
    return {k: ("" if v == NO_RESPONSE else v) for k, v in out.items()}


def convert(issue, base=None):
    cfg = lib.load_config(base)
    labels = {l["name"] if isinstance(l, dict) else l for l in issue.get("labels") or []}
    quelle = f"{cfg['instanz']['repository']}#{issue['number']}"
    if "use-case" in labels:
        f = parse(issue.get("body"), "use-case.yml")
        uid = slug(f.get("titel") or issue["title"])
        fm = {
            "id": uid, "titel": f.get("titel", ""), "art": "use-cases",
            "quelle": quelle, "instanz": cfg["instanz"]["kennung"], "geaendert": lib.today(),
            "anwendungsfall": f.get("anwendungsfall", ""),
            "sektoren": [s.strip() for s in re.split(r"[,;\s]+", f.get("sektoren", "")) if s.strip()],
            "pruefstelle": f.get("pruefstelle", ""),
            "pruefstellen_frage": (f.get("pruefstellen_frage") or "").split(":")[0],
            "fakten": [l.strip("-* ").strip() for l in f.get("fakten", "").splitlines() if l.strip()],
            "credentials": f.get("credentials", ""),
            "quellen": [l.strip("-* ").strip() for l in f.get("quellen", "").splitlines() if l.strip()],
        }
        path = lib.root(base) / "beitraege" / "use-cases" / f"{uid}.md"
        lib.write_md(path, fm, f.get("zusammenfassung", ""))
        return path
    if "glossar" in labels:
        f = parse(issue.get("body"), "glossar.yml")
        tid = slug(f.get("begriff") or issue["title"])
        fm = {
            "id": tid, "titel": f.get("begriff", ""), "art": "glossar",
            "quelle": quelle, "instanz": cfg["instanz"]["kennung"], "geaendert": lib.today(),
            "anwendungsfall": f.get("anwendungsfall", ""), "aenderungsart": f.get("aenderungsart", ""),
            "quellen": [l.strip("-* ").strip() for l in f.get("quellen", "").splitlines() if l.strip()],
        }
        path = lib.root(base) / "beitraege" / "glossar" / f"{tid}.md"
        lib.write_md(path, fm, f.get("definition", ""))
        return path
    raise ValueError("Issue trägt weder Label use-case noch glossar")


def main():
    issue = json.load(open(sys.argv[1], encoding="utf-8"))
    print(convert(issue))
    return 0


if __name__ == "__main__":
    sys.exit(main())
