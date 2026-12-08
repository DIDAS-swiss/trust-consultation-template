#!/usr/bin/env python3
"""Store an accepted issue as a file under contributions/ (spec §5.4, §6.3a).

The workflow issue-to-contribution.yml calls this script when the host
organisation labels an issue:

  - "accepted" on a use-case or glossary issue
        -> contributions/use-cases/<id>.md or contributions/glossary/<id>.md
  - "change-request" on a question
        -> contributions/change-requests/question-<number>.md

The script reads the form fields from the issue text. The workflow opens a pull
request in the instance with the file; the host organisation completes it there
(for a change request: aspect, sectors, who is affected, requested outcome).
After the merge, contribute.yml submits it to the central repository.

  python3 scripts/issue_to_contribution.py issue.json
"""

import json
import re
import sys
import unicodedata

import forms as formdefs
import lib

NO_RESPONSE = "_No response_"



def sector_codes(text):
    """Codes from the sector field: dropdown choices '47 · Retail trade, ...' joined by
    ', ', or codes typed by hand ('47, 85'). 'Other' is left out."""
    return re.findall(r"(?:^|[,;]\s*)([A-Z]|\d{2})(?=\s*(?:·|[,;]|$))", (text or "").strip())

def slug(text):
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("Ä", "ae"), ("Ö", "oe"), ("Ü", "ue")):
        text = text.replace(a, b)
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", t)).strip("-")[:60] or "contribution"


def parse(body, form_file):
    """{field id: text} from an issue text written with the form."""
    spec = next(f for f in formdefs.FORMS if f[0] == form_file)
    labels = {"Scenario": "scenario"}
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


def lines(text):
    return [l.strip("-* ").strip() for l in (text or "").splitlines() if l.strip()]


def convert(issue, base=None):
    cfg = lib.load_config(base)
    labels = {l["name"] if isinstance(l, dict) else l for l in issue.get("labels") or []}
    source = f"{cfg['instance']['repository']}#{issue['number']}"
    common = {"source": source, "instance": cfg["instance"]["id"], "changed": lib.today()}
    root = lib.root(base) / "contributions"
    if "question" in labels and "change-request" in labels:
        f = parse(issue.get("body"), "question.yml")
        fm = {"id": f"question-{issue['number']}", "title": re.sub(r"^\[Question\]\s*", "", issue["title"]),
              "kind": "change-requests", **common, "scenario": f.get("scenario", ""),
              # completed by the host organisation in the pull request (checks.py requires them)
              "aspect": "", "sectors": [], "affected": "", "outcome": ""}
        path = root / "change-requests" / f"question-{issue['number']}.md"
        lib.write_md(path, fm, f.get("question", ""))
        return path
    if "use-case" in labels:
        f = parse(issue.get("body"), "use-case.yml")
        uid = slug(f.get("title") or issue["title"])
        fm = {"id": uid, "title": f.get("title", ""), "kind": "use-cases", **common,
              "scenario": f.get("scenario", ""),
              "sectors": sector_codes(f.get("sectors", "")),
              "verifier": f.get("verifier", ""),
              "verifier_question": (f.get("verifier_question") or "").split(":")[0],
              "facts": lines(f.get("facts")), "credentials": f.get("credentials", ""),
              "references": lines(f.get("references"))}
        path = root / "use-cases" / f"{uid}.md"
        lib.write_md(path, fm, f.get("summary", ""))
        return path
    if "glossary" in labels:
        f = parse(issue.get("body"), "glossary.yml")
        tid = slug(f.get("term") or issue["title"])
        fm = {"id": tid, "title": f.get("term", ""), "kind": "glossary", **common,
              "scenario": f.get("scenario", ""), "change_type": f.get("change_type", ""),
              "references": lines(f.get("references"))}
        path = root / "glossary" / f"{tid}.md"
        lib.write_md(path, fm, f.get("definition", ""))
        return path
    raise ValueError("issue has none of the labels use-case, glossary, or question with change-request")


def main():
    issue = json.load(open(sys.argv[1], encoding="utf-8"))
    print(convert(issue))
    return 0


if __name__ == "__main__":
    sys.exit(main())
