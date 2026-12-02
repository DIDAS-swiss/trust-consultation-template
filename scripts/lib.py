"""Gemeinsame Funktionen der Werkzeuge: Konfiguration, Front Matter, Sektoren.

Alle Werkzeuge arbeiten relativ zu einem Repository-Wurzelverzeichnis (ROOT).
Standard ist das Verzeichnis über scripts/; das Harness setzt es auf eine
erzeugte Instanz.
"""

import csv
import datetime
import os
import pathlib
import re

import yaml

ROOT = pathlib.Path(os.environ.get("INSTANZ_ROOT") or pathlib.Path(__file__).resolve().parent.parent)

ARTEN = ("use-cases", "trustflow", "glossar")
AKTIONEN = ("use_case", "credential", "aenderung", "glossar", "trustflow", "frage")
PFLICHT_SHARED = ("id", "titel", "version", "kontexte", "sektoren", "quelle", "geaendert")
PFLICHT_BEITRAG = ("id", "titel", "art", "quelle", "geaendert")
# Stufen nach GOVERNANCE.md des Use-Case-Repositorys (Vorgabe Ziff. 6a.1)
STUFEN = ("signal", "candidate", "qualified", "active", "maintained", "deprecated")


class KonfigFehler(ValueError):
    pass


def root(path=None):
    return pathlib.Path(path) if path else ROOT


def load_config(base=None):
    path = root(base) / "config" / "instanz.yml"
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def sector_table(base=None):
    """{kennung: {"kennung", "ebene", "titel", "abschnitt"}} aus shared/sektoren.csv
    (Abschnitte als Buchstabe, Abteilungen als zweistellige Zahl)."""
    path = root(base) / "shared" / "sektoren.csv"
    out = {}
    if path.exists():
        with open(path, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                out[r["kennung"]] = r
    return out


def validate_config(cfg, base=None):
    """Liste der Fehler in config/instanz.yml (leer = gültig)."""
    errors = []
    for key in ("traegerorganisation", "instanz", "kontakt", "vorlage", "zentral", "anwendungsfaelle", "aktionen"):
        if key not in cfg:
            errors.append(f"config/instanz.yml: Abschnitt «{key}» fehlt")
    inst = cfg.get("instanz") or {}
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", str(inst.get("kennung") or "")):
        errors.append("config/instanz.yml: instanz.kennung muss aus Kleinbuchstaben, Ziffern und Bindestrichen bestehen")
    if not (cfg.get("anwendungsfaelle") or []):
        errors.append("config/instanz.yml: anwendungsfaelle muss mindestens einen Wert enthalten")
    for a in AKTIONEN:
        if (cfg.get("aktionen") or {}).get(a) not in ("instanz", "zentral"):
            errors.append(f"config/instanz.yml: aktionen.{a} muss «instanz» oder «zentral» sein")
    table = sector_table(base)
    for s in cfg.get("sektoren") or []:
        if str(s) not in table:
            errors.append(f"config/instanz.yml: Sektor {s!r} ist weder Abschnitt noch Abteilung in shared/sektoren.csv")
    for x in cfg.get("ausschluesse") or []:
        if not re.fullmatch(r"(use-cases|credentials|trustflow|glossar)/[^/\s]+", str(x)):
            errors.append(f"config/instanz.yml: Ausschluss {x!r} muss <art>/<id> sein")
    logo = (cfg.get("traegerorganisation") or {}).get("logo")
    if logo and not (root(base) / logo).exists():
        errors.append(f"config/instanz.yml: Logo {logo!r} fehlt")
    for k in ("primaer", "sekundaer"):
        v = ((cfg.get("traegerorganisation") or {}).get("farben") or {}).get(k, "")
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(v)):
            errors.append(f"config/instanz.yml: farben.{k} muss eine Farbe #rrggbb sein")
    return errors


FM = re.compile(r"\A---\n(.*?)\n---\n?(.*)\Z", re.S)


def read_md(path):
    """(front matter, body) einer Markdown-Datei; ({}, text) ohne Front Matter."""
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
    return os.environ.get("INSTANZ_HEUTE") or datetime.date.today().isoformat()


def github_url(repo, path=""):
    return f"https://github.com/{repo}" + (f"/blob/main/{path}" if path else "")


def issue_form_url(repo, template):
    return f"https://github.com/{repo}/issues/new?template={template}"
