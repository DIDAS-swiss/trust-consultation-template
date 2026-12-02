# beitraege/

Beiträge dieser Instanz an die zentralen Repositories (Ziff. 6.3 der Vorgabe).

| Verzeichnis | Ziel | Weg |
|---|---|---|
| `use-cases/` | Use-Case-Repository | Pull Request mit `intake/_beitrag-<instanz>.csv` |
| `glossar/` | DIDAS-Glossar | Pull Request mit `spec/terms-definitions/<id>.md` |
| `trustflow/` | Trust-Flow-Diagram-Repository | Pull Request mit `<sektor>/flows/<id>.md` |
| `evidenz/` | Use-Case-Repository | Issue «Change to an entry» (Antrag auf eine höhere Stufe) |

Jede Datei beginnt mit Front Matter. Pflichtfelder: `id`, `titel`, `art`, `quelle`,
`geaendert`; bei Evidenz `id` (zentraler Eintrag), `art: evidenz`, `quelle`,
`ziel_stufe` und `nachweise`. Ein Feld `stufe` ist nicht zulässig (Ziff. 6a.2).
Angenommene Issues legt der Workflow `issue-to-beitrag.yml` hier ab.
