"""Tools of the acceptance harness: create an instance from the template, provide the
central repositories, run the scripts.

The harness replays the use of the template by the stakeholders (user stories). It
creates an instance the way "Use this template" does: a copy of the template in which
the host organisation changes only config/instance.yml. The central repositories are
snapshots from harness/fixtures/central, created as Git repositories; with
HARNESS_CENTRAL=<dir> (sub-directories use-cases, trust-flows, glossary) the harness
reads real working copies.
"""

import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

import yaml

TEMPLATE = pathlib.Path(__file__).resolve().parent.parent
FIXTURES = TEMPLATE / "harness" / "fixtures" / "central"
sys.path.insert(0, str(TEMPLATE / "scripts"))
IGNORE = shutil.ignore_patterns(".git", "_site", ".jekyll-cache", "__pycache__", "gen_*.json", "entries")
TODAY = "2026-12-03"


def run(cwd, *args, env=None, check=True):
    e = dict(os.environ, INSTANCE_ROOT=str(cwd), INSTANCE_TODAY=TODAY, PYTHONDONTWRITEBYTECODE="1")
    e.pop("GH_TOKEN", None)
    e.update(env or {})
    r = subprocess.run([sys.executable, *args], cwd=cwd, env=e, capture_output=True, text=True)
    if check and r.returncode:
        raise AssertionError(f"{' '.join(args)} -> {r.returncode}\n{r.stdout}\n{r.stderr}")
    return r


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True).stdout.strip()


def git_init(path, message="state"):
    git(path, "init", "-q", "-b", "main")
    git(path, "config", "user.name", "harness")
    git(path, "config", "user.email", "harness@example.org")
    git(path, "add", "-A")
    git(path, "commit", "-q", "-m", message)


class Setup:
    """An instance and the central repositories in a temporary directory."""

    def __init__(self, config=None):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="harness-"))
        self.instance = self.tmp / "instance"
        shutil.copytree(TEMPLATE, self.instance, ignore=IGNORE)
        shutil.rmtree(self.instance / "docs" / "templates", ignore_errors=True)
        live = os.environ.get("HARNESS_CENTRAL")
        if live:
            self.central = pathlib.Path(live)
        else:
            self.central = self.tmp / "central"
            shutil.copytree(FIXTURES, self.central)
            for d in ("use-cases", "trust-flows", "glossary"):
                git_init(self.central / d)
        self.configure(dict({"is_template": False,
                             "instance": {"id": "test-instance", "title": "Test workspace",
                                          "description": "Workspace for the acceptance tests.",
                                          "repository": "example-org/test-instance"},
                             "host_organisation": {"name": "Example office", "short_name": "EO",
                                                   "logo": "assets/logo.svg",
                                                   "colours": {"primary": "#123456", "secondary": "#654321"}},
                             "contact": {"email": "workspace@example.org",
                                         "note": "Acceptance of the participation terms by e-mail."},
                             "scenarios": ["Shop", "Online"]}, **(config or {})))
        git_init(self.instance, "instance from the template")

    # The host organisation changes only config/instance.yml (spec §1.3)
    def configure(self, values):
        path = self.instance / "config" / "instance.yml"
        cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
        for k, v in values.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
        path.write_text(yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False), encoding="utf-8")
        return cfg

    def script(self, name, *args, check=True, env=None):
        return run(self.instance, f"scripts/{name}", *args, check=check, env=env)

    def sync(self):
        r = self.script("sync_shared.py", "--use-cases", str(self.central / "use-cases"),
                        "--trust-flows", str(self.central / "trust-flows"), "--glossary", str(self.central / "glossary"),
                        check=False)
        return r, (json.loads(r.stdout) if r.stdout.strip().startswith("{") else {})

    def apply(self, *build_args):
        self.script("instance.py", "forms")
        self.script("instance.py", "build", *build_args)

    def check(self, *args):
        r = self.script("checks.py", *args, check=False)
        return [l[len("::error::"):] for l in r.stdout.splitlines() if l.startswith("::error::")]

    def data(self, name):
        return json.loads((self.instance / "docs" / "_data" / f"gen_{name}.json").read_text(encoding="utf-8"))

    def form(self, file):
        return yaml.safe_load((self.instance / ".github" / "ISSUE_TEMPLATE" / file).read_text(encoding="utf-8"))

    def commit(self, message):
        git(self.instance, "add", "-A")
        git(self.instance, "commit", "-q", "-m", message)

    def cleanup(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


def issue_text(form, values):
    """The text of an issue as GitHub writes it from a form."""
    parts = []
    for f in form["body"]:
        if f.get("type") == "markdown":
            continue
        v = values.get(f["id"], "")
        parts.append(f"### {f['attributes']['label']}\n\n{v or '_No response_'}")
    return "\n\n".join(parts)


def jekyll_build(instance):
    """Jekyll build of the website if HARNESS_JEKYLL names a command, else None."""
    cmd = os.environ.get("HARNESS_JEKYLL")
    if not cmd:
        return None
    out = instance / "_site"
    r = subprocess.run(f"{cmd} build -s {instance / 'docs'} -d {out}", shell=True, capture_output=True, text=True)
    if r.returncode:
        raise AssertionError(r.stdout + r.stderr)
    return out
