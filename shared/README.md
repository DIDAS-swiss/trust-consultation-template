# shared/

Kopien von Einträgen aus den zentralen Repositories von DIDAS. Schreibgeschützt.

- `use-cases/`, `use-cases/credentials/`: aus dem Use-Case-Repository
- `trustflow/`: aus dem Trust-Flow-Diagram-Repository
- `glossar/`: aus dem DIDAS-Glossar
- `sektoren.csv`: gültige Sektoren (ISIC Rev. 5 / NOGA 2025) aus den zentralen Repositories
- `abgleich.json`: Stand und Versionen des letzten Abgleichs

Nur der Workflow `sync-shared.yml` ändert diese Dateien (Ziff. 6.5 der Vorgabe).
Änderungen an Einträgen gehen über `beitraege/` oder direkt an das zentrale
Repository.
