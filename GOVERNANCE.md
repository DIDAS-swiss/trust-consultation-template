# Roles and decision paths

## 1 Roles

1.1 **DIDAS** maintains the template and the central repositories, reviews
contributions to the central repositories and moderates in the start phase.

1.2 The **host organisation** is responsible for the instance and its content and
decides on releases in the instance.

1.3 **Contributors** write issues, pull requests and comments within the participation
terms.

## 2 Decision paths

2.1 The host organisation approves pull requests in the instance (CODEOWNERS).

2.2 A use-case or glossary issue is accepted when the host organisation sets the label
`accepted`. The workflow `issue-to-contribution.yml` stores it under `contributions/`.

2.3 A question that reveals an obstacle to using swiyu is forwarded when the host
organisation sets the label `change-request`. The host organisation completes aspect,
sectors, who is affected and the requested outcome in the pull request;
`contribute.yml` then opens a change request in swiyu-change-requests.

2.4 An answer that applies to all participants is labelled `for-all` and appears on the
page "Questions".

2.5 DIDAS reviews and accepts contributions to the central repositories per their
GOVERNANCE.md.

2.6 The stage of a use case or credential changes only in the central repository
(`signal`, `candidate`, `qualified`, `active`, `maintained`, `deprecated`). An instance
requests a promotion with evidence from `contributions/evidence/`.

2.7 The host organisation records the state of a scenario in the instance in
`instance_status`, separate from the central stage.

## 3 Open points (proposals, decision pending)

3.1 **Visibility:** the template is public. An instance can start as private and opens
once the host organisation releases it. Public are in particular the specification, use
cases, glossary terms and front-end flows; back-end details stay confidential unless
anonymised.

3.2 **Acceptance of the participation terms:** by e-mail to the contact address of the
instance; the host organisation keeps the register outside the repository; access to a
private instance only after acceptance.

3.3 **Separation from the closed exchange:** chat, meetings, documents with information
on individual companies and confidential documents belong in the closed exchange;
specification, use cases, glossary, templates, answers that apply to all and anonymised
evidence belong in the repository.

3.4 **Transfer:** an instance can be transferred to the GitHub organisation of the host
organisation. The sync keeps working afterwards.
