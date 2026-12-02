"""Hilfsmittel des Harness: Instanz aus der Vorlage erzeugen, zentrale Repositories
bereitstellen, Werkzeuge ausführen.

Das Harness spielt die Nutzung durch die Beteiligten nach (User Stories in der
Planung der Vorlage). Es erzeugt eine Instanz so, wie «Use this template» es tut:
eine Kopie der Vorlage, in der die Trägerorganisation nur config/instanz.yml
ändert. Die zentralen Repositories sind Momentaufnahmen aus harness/fixtures/zentral,
als Git-Repositories angelegt; mit HARNESS_ZENTRAL=<verzeichnis> (Unterordner
use-cases, trustflow, glossar) liest das Harness echte Arbeitskopien.
"""

import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

import yaml

VORLAGE = pathlib.Path(__file__).resolve().parent.parent
FIXTURES = VORLAGE / "harness" / "fixtures" / "zentral"
sys.path.insert(0, str(VORLAGE / "scripts"))
IGNORIEREN = shutil.ignore_patterns(".git", "_site", ".jekyll-cache", "__pycache__", "gen_*.json", "eintraege")
HEUTE = "2026-12-02"


def run(cwd, *args, env=None, check=True):
    e = dict(os.environ, INSTANZ_ROOT=str(cwd), INSTANZ_HEUTE=HEUTE, PYTHONDONTWRITEBYTECODE="1")
    e.pop("GH_TOKEN", None)
    e.update(env or {})
    r = subprocess.run([sys.executable, *args], cwd=cwd, env=e, capture_output=True, text=True)
    if check and r.returncode:
        raise AssertionError(f"{' '.join(args)} -> {r.returncode}\n{r.stdout}\n{r.stderr}")
    return r


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True).stdout.strip()


def git_init(path, message="Stand"):
    git(path, "init", "-q", "-b", "main")
    git(path, "config", "user.name", "harness")
    git(path, "config", "user.email", "harness@example.org")
    git(path, "add", "-A")
    git(path, "commit", "-q", "-m", message)


class Umgebung:
    """Eine Instanz und die zentralen Repositories in einem temporären Verzeichnis."""

    def __init__(self, konfiguration=None):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="harness-"))
        self.instanz = self.tmp / "instanz"
        shutil.copytree(VORLAGE, self.instanz, ignore=IGNORIEREN)
        shutil.rmtree(self.instanz / "docs" / "vorlagen", ignore_errors=True)
        live = os.environ.get("HARNESS_ZENTRAL")
        if live:
            self.zentral = pathlib.Path(live)
        else:
            self.zentral = self.tmp / "zentral"
            shutil.copytree(FIXTURES, self.zentral)
            for d in ("use-cases", "trustflow", "glossar"):
                git_init(self.zentral / d)
        self.konfigurieren(dict({"ist_vorlage": False,
                                 "instanz": {"kennung": "test-instanz", "titel": "Test-Arbeitsraum",
                                             "beschreibung": "Arbeitsraum für die Abnahmeprüfung.",
                                             "repository": "beispiel-org/test-instanz"},
                                 "traegerorganisation": {"name": "Beispielamt", "kurzname": "BA",
                                                         "logo": "assets/logo.svg",
                                                         "farben": {"primaer": "#123456", "sekundaer": "#654321"}},
                                 "kontakt": {"email": "arbeitsraum@example.org",
                                             "hinweis": "Annahme der Teilnahmebedingungen per E-Mail."},
                                 "anwendungsfaelle": ["Laden", "Online"]}, **(konfiguration or {})))
        git_init(self.instanz, "Instanz aus der Vorlage")

    # Die Trägerorganisation ändert nur config/instanz.yml (Ziff. 1.3)
    def konfigurieren(self, werte):
        path = self.instanz / "config" / "instanz.yml"
        cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
        for k, v in werte.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
        path.write_text(yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False), encoding="utf-8")
        return cfg

    def config(self):
        return yaml.safe_load((self.instanz / "config" / "instanz.yml").read_text(encoding="utf-8"))

    def skript(self, name, *args, check=True, env=None):
        return run(self.instanz, f"scripts/{name}", *args, check=check, env=env)

    def abgleich(self):
        r = self.skript("sync_shared.py", "--use-cases", str(self.zentral / "use-cases"),
                        "--trustflow", str(self.zentral / "trustflow"), "--glossar", str(self.zentral / "glossar"),
                        check=False)
        return r, (json.loads(r.stdout) if r.stdout.strip().startswith("{") else {})

    def anwenden(self):
        self.skript("instanz.py", "forms")
        self.skript("instanz.py", "build")

    def pruefen(self, *args):
        r = self.skript("checks.py", *args, check=False)
        return [l[len("::error::"):] for l in r.stdout.splitlines() if l.startswith("::error::")]

    def daten(self, name):
        return json.loads((self.instanz / "docs" / "_data" / f"gen_{name}.json").read_text(encoding="utf-8"))

    def formular(self, datei):
        return yaml.safe_load((self.instanz / ".github" / "ISSUE_TEMPLATE" / datei).read_text(encoding="utf-8"))

    def commit(self, message):
        git(self.instanz, "add", "-A")
        git(self.instanz, "commit", "-q", "-m", message)

    def aufraeumen(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


def issue_text(form, werte):
    """Den Text eines Issues so erzeugen, wie GitHub ihn aus einem Formular schreibt."""
    teile = []
    for f in form["body"]:
        if f.get("type") == "markdown":
            continue
        v = werte.get(f["id"], "")
        teile.append(f"### {f['attributes']['label']}\n\n{v or '_No response_'}")
    return "\n\n".join(teile)


def jekyll_build(instanz):
    """Jekyll-Build der Website, wenn HARNESS_JEKYLL einen Befehl nennt, sonst None."""
    cmd = os.environ.get("HARNESS_JEKYLL")
    if not cmd:
        return None
    out = instanz / "_site"
    r = subprocess.run(f"{cmd} build -s {instanz / 'docs'} -d {out}", shell=True, capture_output=True, text=True)
    if r.returncode:
        raise AssertionError(r.stdout + r.stderr)
    return out
