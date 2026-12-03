# shared/

Copies of entries from the central repositories of DIDAS. Read-only.

- `use-cases/`, `use-cases/credentials/`: from the use-case repository
- `trust-flows/`: from the Trust Flow Diagram Repository
- `glossary/`: from the DIDAS Glossary
- `sectors.csv`: valid sectors (ISIC Rev. 5 / NOGA 2025) from the central repositories
- `sync.json`: date and versions of the last sync

Only the workflow `sync-shared.yml` changes these files (spec §6.5). Changes to entries
go through `contributions/` or directly to the central repository.
