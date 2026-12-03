# Contributing

## Paths

1. **Issue** with one of the forms: question, requirement, use case, glossary term,
   test plan, bug. Every form asks for the scenario.
2. **Pull request** for changes to `docs/`, `templates/` and `contributions/`.
3. Changes to `shared/` are not allowed; they go to the central repository.

## Languages

The website and the templates are in English. Contributions in English, German,
French or Italian are accepted.

## Confidential information

1. Issues and pull requests must not contain confidential business information or real
   personal data.
2. Confidential matters belong in the closed exchange among participants.
3. Content that is to become binding or public is moved into the repository. The
   repository does not refer to confidential content.

## Writing rules

The rules apply to all texts in the repository and on the website, including
generated texts (spec §9.4).

1. Texts follow the conventions of technical and legal documentation: terms used
   consistently per the glossary, numbered provisions, references to legal bases with
   the exact provision.
2. Normative language with fixed meaning: "must" states an obligation, "may" a
   permission, "can" a possibility.
3. German texts follow Swiss spelling: "ss" instead of «ß».
4. Excluded are rhetorical contrasts, slogans, evaluative adjectives without evidence,
   filler phrases and hedging openers.
5. Every statement names its source or is marked as assessment, assumption or open
   question.
6. Persons are not named; organisations only where they agreed.

`scripts/checks.py` checks the automatically checkable part (list in
`scripts/writing-rules.yml`).

## Checks

Every pull request runs `checks.yml`: configuration, issue forms, front matter,
read-only `shared/` and stage, links, writing rules, and the acceptance harness.
