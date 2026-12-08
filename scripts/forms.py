"""The issue forms of the instance (spec §5) as data.

scripts/instance.py forms writes .github/ISSUE_TEMPLATE/*.yml from them. The
options of the required field "Scenario" come from config/instance.yml
(spec §5.3); all other fields are fixed here and apply to every instance.
"""

NOTICE = ("**Notice:** Do not enter confidential business information or real personal data. "
          "The issue is visible to everyone who can see the repository. "
          "Confidential matters belong in the closed exchange among participants.")

VERIFIER_QUESTIONS = [
    "identity: Who are you?",
    "qualification: What are you qualified or entitled to do?",
    "attestation: Is this statement true?",
    "permission: Are you allowed to do or receive something?",
    "membership: Do you belong to a group?",
]


def _ta(fid, label, description="", required=False, placeholder=""):
    f = {"type": "textarea", "id": fid, "attributes": {"label": label}}
    if description:
        f["attributes"]["description"] = description
    if placeholder:
        f["attributes"]["placeholder"] = placeholder
    if required:
        f["validations"] = {"required": True}
    return f


def _in(fid, label, description="", required=False):
    f = _ta(fid, label, description, required)
    f["type"] = "input"
    return f


def _dd(fid, label, options, description="", required=False):
    f = {"type": "dropdown", "id": fid, "attributes": {"label": label, "options": list(options)}}
    if description:
        f["attributes"]["description"] = description
    if required:
        f["validations"] = {"required": True}
    return f


# file, name, description, title prefix, label, fields (without notice and scenario)
FORMS = [
    ("question.yml", "Question", "Question to the host organisation or to DIDAS", "[Question] ", "question", [
        _dd("addressee", "Addressed to", ["Host organisation", "DIDAS"], required=True),
        _ta("question", "Question", "One question per issue. The answer applies to all participants.", required=True),
        _ta("context", "Reference", "Page, section or document the question refers to."),
    ]),
    ("requirement.yml", "Requirement", "Requirement for the specification of the project", "[Requirement] ", "requirement", [
        _ta("requirement", "Requirement",
            "In normative language: 'must', 'may', 'can'. One requirement per issue.", required=True),
        _ta("rationale", "Rationale", "Why the requirement is needed.", required=True),
        _ta("references", "References", "Legal basis, standard or document, with the exact provision."),
    ]),
    ("use-case.yml", "Use case", "Proposal of a new use case", "[Use case] ", "use-case", [
        _in("title", "Title", "One verification decision, e.g. 'Check entitlement at entry'.", required=True),
        _ta("summary", "Summary", "40 to 70 words: who decides what, based on which facts.", required=True),
        _in("verifier", "Verifier (role)", "The verifying party as a role, e.g. 'entry control'.", required=True),
        _dd("verifier_question", "Verifier question", VERIFIER_QUESTIONS, required=True),
        _ta("facts", "Facts to prove", "One fact per line, not documents.", required=True),
        _ta("credentials", "Credentials", "Which credentials provide the facts, as far as known."),
        _in("sectors", "Sectors", "Two-digit ISIC/NOGA divisions, comma-separated, e.g. 47."),
        _ta("references", "Sources", "One source per line, with a link."),
    ]),
    ("glossary.yml", "Glossary term", "New or changed term", "[Term] ", "glossary", [
        _dd("change_type", "Type", ["New term", "Change to a term"], required=True),
        _in("term", "Term", "The term in its base form.", required=True),
        _ta("definition", "Definition", "One sentence, without using the term itself.", required=True),
        _ta("references", "Sources", "Standard, legal basis or publication, with the exact provision.", required=True),
    ]),
    ("test.yml", "Test plan", "Registration of a test in the sandbox", "[Test] ", "test", [
        _ta("goal", "Subject and test question",
            "Scenario, channel, procedure and the assumption the test is to confirm (test plan, Table 1 no. 1).", required=True),
        _ta("procedure", "Stages and parties",
            "Stages with milestones, parties with roles and dependencies (test plan, Table 1 no. 2 and 4).", required=True),
        _ta("metrics", "Metrics", "Chosen metrics with baseline and target (test plan, section Metrics)."),
        _in("period", "Period", "Planned start and end.", required=True),
        _dd("personal_data", "Personal data", [
            "No personal data",
            "Test data only",
            "Real personal data per templates/test-concept-personal-data.md",
        ], required=True),
    ]),
    ("bug.yml", "Bug", "Error in content or on the website", "[Bug] ", "bug", [
        _in("location", "Location", "URL or file where the error occurs.", required=True),
        _ta("description", "Description", "What is wrong.", required=True),
        _ta("expected", "Expected", "What would be correct, with a source where needed."),
    ]),
]

# Actions per spec §4.8: (key, label, instance form, (central key, central form))
ACTIONS = [
    ("use_case", "Register a use case", "use-case.yml", ("use_cases", "use-case-candidate.yml")),
    ("credential", "Register a credential need or offer", None, ("use_cases", "credential-signal.yml")),
    ("change", "Change an entry or request a higher stage", None, ("use_cases", "change-entry.yml")),
    ("glossary", "Propose a glossary term", "glossary.yml", ("glossary", "new-term.yml")),
    ("trust_flow", "Propose or change a trust flow", None, ("trust_flows", "new-flow.yml")),
    ("question", "Ask a question", "question.yml", None),
]
# always in the instance
FIXED_ACTIONS = [
    ("test", "Register a test", "test.yml"),
    ("bug", "Report a bug", "bug.yml"),
]


OTHER_SCENARIO = "Other"
OTHER_SECTOR = "Other (name it in the summary)"


def sector_options(table):
    """Dropdown options from shared/sectors.csv: each section followed by its divisions,
    as '<code> · <title>'."""
    rows = sorted(table.values(), key=lambda r: (r.get("section") or r["code"], r.get("level") != "section", r["code"]))
    return [f"{r['code']} · {r['title']}" for r in rows]


def form(file, name, description, prefix, label, fields, scenarios, sectors=None):
    """sectors: rows of shared/sectors.csv ({code: row}); with them the field
    "sectors" becomes a dropdown with several choices."""
    options = list(scenarios) + ([] if OTHER_SCENARIO in scenarios else [OTHER_SCENARIO])
    body = [{"type": "markdown", "attributes": {"value": NOTICE}},
            _dd("scenario", "Scenario", options,
                "The scenario of the project the contribution refers to.", required=True)]
    for f in fields:
        if f.get("id") == "sectors" and sectors:
            f = _dd("sectors", "Sectors", sector_options(sectors) + [OTHER_SECTOR],
                    "ISIC Rev. 5 / NOGA 2025 sections and divisions of the use-case repository. Several choices possible.")
            f["attributes"]["multiple"] = True
        body.append(f)
    return {"name": name, "description": description, "title": prefix, "labels": [label], "body": body}
