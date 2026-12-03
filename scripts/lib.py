"""Shared functions of the tools: configuration, front matter, sectors.

All tools work relative to a repository root (ROOT). The default is the
directory above scripts/; the harness sets it to a generated instance.
"""

import csv
import datetime
import os
import pathlib
import re

import yaml

ROOT = pathlib.Path(os.environ.get("INSTANCE_ROOT") or pathlib.Path(__file__).resolve().parent.parent)

ACTIONS = ("use_case", "credential", "change", "glossary", "trust_flow", "question")
REQUIRED_SHARED = ("id", "title", "version", "contexts", "sectors", "source", "changed")
REQUIRED_CONTRIBUTION = ("id", "title", "kind", "source", "changed")
# Stages per GOVERNANCE.md of the use-case repository (spec §6a.1)
STAGES = ("signal", "candidate", "qualified", "active", "maintained", "deprecated")


def root(path=None):
    return pathlib.Path(path) if path else ROOT


def load_config(base=None):
    with open(root(base) / "config" / "instance.yml", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def sector_table(base=None):
    """{code: {"code", "level", "title", "section"}} from shared/sectors.csv
    (sections as a letter, divisions as two digits)."""
    path = root(base) / "shared" / "sectors.csv"
    out = {}
    if path.exists():
        with open(path, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                out[r["code"]] = r
    return out


def validate_config(cfg, base=None):
    """Errors in config/instance.yml (empty list = valid)."""
    errors = []
    for key in ("host_organisation", "instance", "contact", "template", "central", "scenarios", "actions"):
        if key not in cfg:
            errors.append(f"config/instance.yml: section '{key}' is missing")
    inst = cfg.get("instance") or {}
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", str(inst.get("id") or "")):
        errors.append("config/instance.yml: instance.id must consist of lower-case letters, digits and hyphens")
    if not (cfg.get("scenarios") or []):
        errors.append("config/instance.yml: scenarios must contain at least one value")
    for a in ACTIONS:
        if (cfg.get("actions") or {}).get(a) not in ("instance", "central"):
            errors.append(f"config/instance.yml: actions.{a} must be 'instance' or 'central'")
    table = sector_table(base)
    for s in cfg.get("sectors") or []:
        if str(s) not in table:
            errors.append(f"config/instance.yml: sector {s!r} is neither a section nor a division in shared/sectors.csv")
    for x in cfg.get("exclusions") or []:
        if not re.fullmatch(r"(use-cases|credentials|trust-flows|glossary)/[^/\s]+", str(x)):
            errors.append(f"config/instance.yml: exclusion {x!r} must be <kind>/<id>")
    host = cfg.get("host_organisation") or {}
    logo = host.get("logo")
    if logo and not (root(base) / logo).exists():
        errors.append(f"config/instance.yml: logo {logo!r} is missing")
    for k in ("primary", "secondary"):
        v = (host.get("colours") or {}).get(k, "")
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(v)):
            errors.append(f"config/instance.yml: colours.{k} must be a colour #rrggbb")
    return errors


FM = re.compile(r"\A---\n(.*?)\n---\n?(.*)\Z", re.S)


def read_md(path):
    """(front matter, body) of a Markdown file; ({}, text) without front matter."""
    text = pathlib.Path(path).read_text(encoding="utf-8")
    m = FM.match(text)
    if not m:
        return {}, text
    return yaml.safe_load(m.group(1)) or {}, m.group(2)


def write_md(path, fm, body):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    head = yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, width=1000).strip()
    path.write_text(f"---\n{head}\n---\n\n{body.strip()}\n", encoding="utf-8")


def today():
    return os.environ.get("INSTANCE_TODAY") or datetime.date.today().isoformat()


def github_url(repo, path=""):
    return f"https://github.com/{repo}" + (f"/blob/main/{path}" if path else "")


def issue_form_url(repo, template):
    return f"https://github.com/{repo}/issues/new?template={template}"
