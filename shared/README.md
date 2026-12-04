# shared/

Copies of entries from the central repositories of DIDAS. Read-only.

- `use-cases/`, `use-cases/credentials/`: from the use-case repository
- `trust-flows/`: from the Trust Flow Diagram Repository
- `glossary/`: from the DIDAS Glossary
- `sectors.csv`: valid sectors (ISIC Rev. 5 / NOGA 2025) from the central repositories
- `sync.json`: date and versions of the last sync

Only the workflow `sync-shared.yml` changes these files (spec §6.5). Changes to entries
go through `contributions/` or directly to the central repository.

## Licences

The copies keep the licence of their source:

| Source | Content | Software |
|---|---|---|
| [use-case repository](https://github.com/DIDAS-swiss/use-case-repository) | CC BY 4.0 (LICENSE-CONTENT there) | MIT |
| [Trust Flow Diagram Repository](https://github.com/DIDAS-swiss/Trust-Flow-Diagram-Repository) | CC BY 4.0 (LICENSE-CONTENT there) | MIT |
| [DIDAS Glossary](https://github.com/DIDAS-swiss/didas-glossary) | CC BY 4.0; quoted material keeps its own licence, see [NOTICE.md](https://github.com/DIDAS-swiss/didas-glossary/blob/main/NOTICE.md) there (e.g. one entry under CC BY-SA 4.0) | MIT |

Every copy names its source in the field `source`.
