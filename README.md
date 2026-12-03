# Trust consultation template

**Website: <https://didas-swiss.github.io/trust-consultation-template/>**

Template for an open workspace for a consultation or a project on the trust
infrastructure (swiyu). Host organisations can be federal offices, cantonal and
municipal administrations, Digital Public Services Switzerland (DVS) or private
companies. DIDAS maintains the template.

## Set up an instance

1. Choose "Use this template" and create the repository in your own organisation.
2. Edit `config/instance.yml`: host organisation, id, contact, sectors, scenarios,
   targets of the actions. Set `is_template` to `false`.
3. Put the logo under `assets/` and enter its path in `config/instance.yml`.
4. Under *Settings → Pages*, choose the source "GitHub Actions".
5. Set up the GitHub App for the sync (see below) and the secrets `SYNC_APP_ID` and
   `SYNC_APP_KEY`.
6. Add the website address to this README and to the repository description.

Code, layout and workflows stay unchanged (spec §1.3). The workflow `pages.yml`
generates the issue forms and the website from the configuration.

## Content

| Path | Content |
|---|---|
| `config/instance.yml` | all settings of the host organisation |
| `docs/` | source of the website (GitHub Pages) |
| `templates/` | document templates in Markdown |
| `shared/` | copies from the central repositories, read-only |
| `contributions/` | contributions to the central repositories |
| `.github/ISSUE_TEMPLATE/` | issue forms, generated from the configuration |
| `.github/workflows/` | website, sync, contributions, checks, template updates |
| `scripts/` | tools of the workflows |
| `harness/` | acceptance tests of the template |

## Central repositories

| Repository | Function in the instance |
|---|---|
| [use-case-repository](https://github.com/DIDAS-swiss/use-case-repository) | use cases and credentials of the chosen sectors or with the instance's marking; forms "Use-case candidate", "Credential need / supply signal", "Change to an entry" |
| [Trust-Flow-Diagram-Repository](https://github.com/DIDAS-swiss/Trust-Flow-Diagram-Repository) | trust flows of the chosen sectors |
| [didas-glossary](https://github.com/DIDAS-swiss/didas-glossary) | terms of the copied use cases |
| [swiyu-change-requests](https://github.com/DIDAS-swiss/swiyu-change-requests) | questions that reveal an obstacle to using swiyu, as change requests |

## Workflows

| Workflow | Trigger | Effect |
|---|---|---|
| `pages.yml` | push to `main`, closed or labelled issues, manual | generate issue forms from the configuration, build and publish the website |
| `sync-shared.yml` | weekly, manual | copy central entries to `shared/`, pull request |
| `contribute.yml` | push to `main` under `contributions/`, manual | pull requests, evidence requests and change requests in the central repositories |
| `issue-to-contribution.yml` | label `accepted` (use case, term) or `change-request` (question) | issue to `contributions/`, pull request |
| `checks.yml` | pull request, push | checks per `scripts/checks.py`, acceptance harness |
| `template-sync.yml` | monthly, manual | take over changes of the template, pull request |

## GitHub App

The sync uses a GitHub App with minimal permissions (spec §6.6):

| Repository | Permission |
|---|---|
| central repositories | Contents: read; for `contribute.yml` also Contents: write and Pull requests: write; Issues: write in the use-case repository and in swiyu-change-requests |
| this instance | Contents: write, Pull requests: write |

## Plans

- GitHub Pages for a private repository requires a paid plan.
- All other functions run on github.com with the Free plan and on GitHub Enterprise Server.

## Local checks

```bash
pip install pyyaml
python3 scripts/instance.py forms
python3 scripts/checks.py
python3 -m unittest discover -s harness -v
```

Participation terms: [templates/participation-terms.md](templates/participation-terms.md).
Roles and decision paths: [GOVERNANCE.md](GOVERNANCE.md). Contribution rules:
[CONTRIBUTING.md](CONTRIBUTING.md).
