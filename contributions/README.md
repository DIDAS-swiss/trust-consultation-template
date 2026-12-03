# contributions/

Contributions of this instance to the central repositories (spec §6.3, §6.3a, §6a.3).

| Directory | Target | Path |
|---|---|---|
| `use-cases/` | use-case repository | pull request with `intake/_contribution-<instance>.csv` |
| `glossary/` | DIDAS Glossary | pull request with `spec/terms-definitions/<id>.md` |
| `trust-flows/` | Trust Flow Diagram Repository | pull request with `<sector>/flows/<id>.md` |
| `evidence/` | use-case repository | issue "Change to an entry" (request for a higher stage) |
| `change-requests/` | swiyu-change-requests | issue "Change request" |

Every file starts with front matter. Required fields: `id`, `title`, `kind`, `source`,
`changed`. Evidence: `id` (central entry), `kind: evidence`, `source`, `target_stage`,
`evidence_items`. Change request: additionally `aspect`, `sectors`, `affected`,
`outcome`. A field `stage` is not allowed (spec §6a.2). The workflow
`issue-to-contribution.yml` stores accepted issues here.
