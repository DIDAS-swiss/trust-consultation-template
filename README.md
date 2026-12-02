# Arbeitsraum Vertrauensinfrastruktur: Vorlage

Klonbare Vorlage für einen offenen Arbeitsraum zu einer Konsultation oder einem
Vorhaben zur Vertrauensinfrastruktur. Trägerorganisationen können Bundesämter,
kantonale und kommunale Verwaltungen, die Digitale Verwaltung Schweiz (DVS) oder
private Unternehmen sein. DIDAS pflegt die Vorlage.

## Instanz einrichten

1. «Use this template» wählen und das Repository in der eigenen Organisation anlegen.
2. `config/instanz.yml` anpassen: Trägerorganisation, Kennung, Kontakt, Sektoren,
   Anwendungsfälle, Ziel der Aktionen. `ist_vorlage` auf `false` setzen.
3. Logo unter `assets/` ablegen und den Pfad in `config/instanz.yml` eintragen.
4. Unter *Settings → Pages* die Quelle «GitHub Actions» wählen.
5. GitHub App für den Abgleich einrichten (siehe unten) und die Secrets
   `SYNC_APP_ID` und `SYNC_APP_KEY` setzen.

Code, Layout und Workflows bleiben unverändert (Ziff. 1.3 der Vorgabe). Der
Workflow `pages.yml` erzeugt Formulare und Website aus der Konfiguration.

## Inhalt

| Pfad | Inhalt |
|---|---|
| `config/instanz.yml` | alle Angaben der Trägerorganisation |
| `docs/` | Quelle der Website (GitHub Pages) |
| `vorlagen/` | Dokumentvorlagen in Markdown |
| `shared/` | Kopien aus den zentralen Repositories, schreibgeschützt |
| `beitraege/` | Beiträge an die zentralen Repositories |
| `.github/ISSUE_TEMPLATE/` | Formulare, erzeugt aus der Konfiguration |
| `.github/workflows/` | Website, Abgleich, Beiträge, Prüfungen, Übernahme der Vorlage |
| `scripts/` | Werkzeuge der Workflows |
| `harness/` | Abnahmeprüfung der Vorlage |

## Zentrale Repositories

| Repository | Funktion in der Instanz |
|---|---|
| [use-case-repository](https://github.com/DIDAS-swiss/use-case-repository) | Use Cases und Credentials der gewählten Sektoren; Formulare «Use-case candidate», «Credential need / supply signal», «Change to an entry» |
| [Trust-Flow-Diagram-Repository](https://github.com/DIDAS-swiss/Trust-Flow-Diagram-Repository) | Trust Flows der gewählten Sektoren |
| [didas-glossary](https://github.com/DIDAS-swiss/didas-glossary) | Begriffe der übernommenen Use Cases |

## Workflows

| Workflow | Auslöser | Wirkung |
|---|---|---|
| `pages.yml` | Push auf `main`, manuell | Formulare aus der Konfiguration erzeugen, Website bauen und veröffentlichen |
| `sync-shared.yml` | wöchentlich, manuell | zentrale Einträge nach `shared/` übernehmen, Pull Request |
| `contribute.yml` | Push auf `main` unter `beitraege/`, manuell | Pull Requests und Evidenz-Anträge in den zentralen Repositories |
| `issue-to-beitrag.yml` | Label `angenommen` | Use-Case- und Glossar-Issues nach `beitraege/`, Pull Request |
| `checks.yml` | Pull Request, Push | Prüfungen nach `scripts/checks.py` |
| `template-sync.yml` | monatlich, manuell | Änderungen der Vorlage übernehmen, Pull Request |

## GitHub App

Der Abgleich verwendet eine GitHub App mit minimalen Berechtigungen (Ziff. 6.6):

| Repository | Berechtigung |
|---|---|
| zentrale Repositories | Contents: read; für `contribute.yml` zusätzlich Contents: write und Pull requests: write; im Use-Case-Repository Issues: write |
| diese Instanz | Contents: write, Pull requests: write |

## Planstufen

- GitHub Pages für ein privates Repository setzt eine kostenpflichtige Planstufe voraus.
- Alle übrigen Funktionen laufen auf github.com mit dem Free-Plan und auf GitHub
  Enterprise Server.

## Prüfung lokal

```bash
pip install pyyaml
python3 scripts/instanz.py forms
python3 scripts/checks.py
python3 -m unittest discover -s harness -v
```

Teilnahmebedingungen: [vorlagen/teilnahmebedingungen.md](vorlagen/teilnahmebedingungen.md).
Rollen und Entscheidungswege: [GOVERNANCE.md](GOVERNANCE.md). Beitragsregeln:
[CONTRIBUTING.md](CONTRIBUTING.md).
