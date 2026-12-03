#!/usr/bin/env python3
"""Sync from the instance to the central repositories (spec §6.3, §6.3a, §6a.3).

Submits the files under contributions/ to the central repositories:

  contributions/use-cases/*.md        -> pull request in the use-case repository with the
                                         staged batch file intake/_contribution-<instance>.csv
                                         (files starting with "_" create an issue there only
                                         after the curators release them)
  contributions/glossary/*.md         -> pull request in the glossary with spec/terms-definitions/<id>.md
  contributions/trust-flows/*.md      -> pull request in the trust flow repository with
                                         <sector>/flows/<id>.md or contributions/<instance>/<id>.md
  contributions/evidence/*.md         -> issue "Change to an entry" in the use-case repository
  contributions/change-requests/*.md   -> issue "Change request" in swiyu-change-requests

Each central repository gets one branch contribution/<instance> and one open
pull request; a new run updates both. Every file names the instance in `source`.
Issues carry a marker, so a second run does not open them again.

  python3 scripts/contribute.py --plan         plan only (default without a token)
  GH_TOKEN=... python3 scripts/contribute.py   submit
"""

import argparse
import base64
import csv
import io
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

import lib

API = "https://api.github.com"
KINDS = ("use-cases", "glossary", "trust-flows", "evidence", "change-requests")
BATCH_COLUMNS = ["id", "title", "stage", "sectors", "proposed_by", "summary", "outcome", "verifier",
                 "verifier_question", "credentials", "sources", "evidence_status", "contexts", "review_notes"]
CR_LABELS = ["change-request", "status: discussion", "needs-steward"]


def contributions(base=None):
    out = {k: [] for k in KINDS}
    root = lib.root(base) / "contributions"
    for kind in out:
        for p in sorted((root / kind).glob("*.md")):
            if p.name == "README.md":
                continue
            fm, body = lib.read_md(p)
            out[kind].append((p, fm, body.strip()))
    return out


def batch_csv(items, cfg):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=BATCH_COLUMNS, lineterminator="\n")
    w.writeheader()
    for _, fm, body in items:
        w.writerow({
            "id": fm["id"], "title": fm.get("title", ""), "stage": "signal",
            "sectors": "; ".join(f"ISIC-{s}" for s in fm.get("sectors") or []),
            "proposed_by": cfg["host_organisation"]["name"], "summary": body,
            "outcome": "; ".join(fm.get("facts") or []), "verifier": fm.get("verifier", ""),
            "verifier_question": fm.get("verifier_question", ""), "credentials": fm.get("credentials", ""),
            "sources": " || ".join(fm.get("references") or []), "evidence_status": "hypothesis",
            "contexts": cfg["instance"]["id"],
            "review_notes": f"Contribution from the instance {cfg['instance']['repository']}, {fm.get('source', '')}",
        })
    return buf.getvalue()


def glossary_file(fm, body, cfg):
    refs = "\n\n".join(f"~ Source: {q}" for q in fm.get("references") or [])
    return (f"[[def: {fm.get('title', fm['id'])}]]\n\n~ {body}\n\n{refs}\n\n"
            f"~ Contributed from {cfg['instance']['repository']} ({fm.get('source', '')}).\n")


def trust_flow_path(fm, sector_dirs, instance_id):
    for s in fm.get("sectors") or []:
        if str(s) in sector_dirs:
            return f"{sector_dirs[str(s)]}/flows/{fm['id']}.md"
    return f"contributions/{instance_id}/{fm['id']}.md"


def plan(base=None, sector_dirs=None):
    cfg = lib.load_config(base)
    c = cfg["central"]
    k = cfg["instance"]["id"]
    b = contributions(base)
    actions = []
    title = f"Contributions from {cfg['host_organisation']['name']} ({k})"
    text = (f"Contributions from the instance [{cfg['instance']['repository']}](https://github.com/{cfg['instance']['repository']}), "
            "created by contribute.yml. Every file names the issue of the instance in `source`.")
    if b["use-cases"]:
        actions.append({"type": "pull_request", "repo": c["use_cases"]["repository"], "branch": f"contribution/{k}",
                        "title": title, "text": text,
                        "files": {f"intake/_contribution-{k}.csv": batch_csv(b["use-cases"], cfg)}})
    if b["glossary"]:
        actions.append({"type": "pull_request", "repo": c["glossary"]["repository"], "branch": f"contribution/{k}",
                        "title": title, "text": text,
                        "files": {f"spec/terms-definitions/{fm['id']}.md": glossary_file(fm, body, cfg)
                                  for _, fm, body in b["glossary"]}})
    if b["trust-flows"]:
        files = {}
        for _, fm, body in b["trust-flows"]:
            head = lib.yaml.safe_dump({x: v for x, v in fm.items() if x != "kind"}, allow_unicode=True, sort_keys=False)
            files[trust_flow_path(fm, sector_dirs or {}, k)] = f"---\n{head}---\n\n{body}\n"
        actions.append({"type": "pull_request", "repo": c["trust_flows"]["repository"], "branch": f"contribution/{k}",
                        "title": title, "text": text, "files": files})
    for p, fm, body in b["evidence"]:
        actions.append({"type": "issue", "repo": c["use_cases"]["repository"], "labels": ["change"],
                        "title": f"[Change] {fm['id']}: stage {fm.get('target_stage', '')} ({k})",
                        "marker": f"<!-- contribution-evidence {k}/{p.name} -->",
                        "body": evidence_text(fm, body)})
    for p, fm, body in b["change-requests"]:
        actions.append({"type": "issue", "repo": c["change_requests"]["repository"], "labels": CR_LABELS,
                        "title": f"[CR] {fm.get('title', fm['id'])}",
                        "marker": f"<!-- contribution-change-request {k}/{p.name} -->",
                        "body": change_request_text(fm, body, cfg)})
    for a in actions:
        if a["type"] == "issue":
            a["body"] += f"\n\n{a['marker']}"
    return actions


def evidence_text(fm, body):
    """Issue text in the fields of the form "Change to an entry" of the use-case repository."""
    items = "\n".join(f"- {n}" for n in fm.get("evidence_items") or []) or "- (none)"
    return (f"### Entry\n\n{fm['id']}\n\n### Kind of change\n\nStage transition\n\n"
            f"### Proposed stage (stage transitions only)\n\n{fm.get('target_stage', '')}\n\n"
            f"### Proposed change\n\nPromotion to the stage `{fm.get('target_stage', '')}` per GOVERNANCE.md, "
            f"requested from the instance ({fm.get('source', '')}).\n\n"
            f"### Evidence and sources\n\n{body}\n\n{items}")


def change_request_text(fm, body, cfg):
    """Issue text in the fields of the form "Change request" of swiyu-change-requests."""
    sectors = ", ".join(fm.get("sectors") or [])
    return (f"### Primary aspect\n\n{fm.get('aspect', '')}\n\n### Secondary aspects\n\n_No response_\n\n"
            f"### Your role\n\nGoverning authority (federal, cantonal, sectoral)\n\n"
            f"### Problem\n\n{body}\n\n### Who is affected\n\n{fm.get('affected', '')}\n\n"
            f"### Requested outcome\n\n{fm.get('outcome', '')}\n\n### Sectors affected\n\n{sectors}\n\n"
            f"### Evidence\n\nRaised as a question in the consultation {cfg['instance']['title']} "
            f"({fm.get('source', '')}), scenario: {fm.get('scenario', '')}.\n\n"
            f"### Timing\n\nNo known deadline\n\n### Disclosure of interests\n\n"
            f"Submitted by the instance {cfg['instance']['repository']} on behalf of {cfg['host_organisation']['name']}.")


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
        if a["type"] == "issue":
            q = urllib.parse.quote(f'repo:{repo} is:issue in:body "{a["marker"].split()[1]} {a["marker"].split()[2]}"')
            found = gh.api("GET", f"/search/issues?q={q}") or {}
            if found.get("total_count"):
                log(f"issue exists: {found['items'][0]['html_url']}")
                continue
            r = gh.api("POST", f"/repos/{repo}/issues", {"title": a["title"], "body": a["body"], "labels": a["labels"]})
            done.append(r.get("html_url"))
            continue
        default = gh.api("GET", f"/repos/{repo}")["default_branch"]
        head = gh.api("GET", f"/repos/{repo}/git/ref/heads/{default}")["object"]["sha"]
        if gh.api("GET", f"/repos/{repo}/git/ref/heads/{a['branch']}") is None:
            gh.api("POST", f"/repos/{repo}/git/refs", {"ref": f"refs/heads/{a['branch']}", "sha": head})
        for path, content in a["files"].items():
            cur = gh.api("GET", f"/repos/{repo}/contents/{path}?ref={a['branch']}")
            body = {"message": f"Contribution: {path}", "branch": a["branch"],
                    "content": base64.b64encode(content.encode()).decode()}
            if cur and cur.get("sha"):
                if base64.b64decode(cur.get("content", "")).decode(errors="ignore") == content:
                    continue
                body["sha"] = cur["sha"]
            gh.api("PUT", f"/repos/{repo}/contents/{path}", body)
        owner = repo.split("/")[0]
        pulls = gh.api("GET", f"/repos/{repo}/pulls?state=open&head={owner}:{a['branch']}") or []
        if pulls:
            done.append(pulls[0]["html_url"])
        else:
            r = gh.api("POST", f"/repos/{repo}/pulls", {"title": a["title"], "body": a["text"],
                                                       "head": a["branch"], "base": default})
            done.append(r.get("html_url"))
    return done


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--trust-flows", default=".central/trust-flows", help="working copy for the sector directories")
    a = ap.parse_args()
    tf = lib.root(a.root) / a.trust_flows
    sector_dirs = {}
    for sp in tf.glob("*/sector.yaml") if tf.exists() else []:
        d = lib.yaml.safe_load(sp.read_text(encoding="utf-8")) or {}
        if (d.get("noga") or {}).get("division"):
            sector_dirs[str(d["noga"]["division"])] = sp.parent.name
    actions = plan(a.root, sector_dirs)
    token = os.environ.get("GH_TOKEN")
    if a.plan or not token:
        print(json.dumps(actions, ensure_ascii=False, indent=1))
        return 0
    for url in execute(actions, GitHub(token)):
        print(url)
    return 0


if __name__ == "__main__":
    sys.exit(main())
