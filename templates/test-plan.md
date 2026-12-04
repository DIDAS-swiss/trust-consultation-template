# Test plan

Annex A to the participation terms. One test plan per participant, completed with
DIDAS and confirmed in text form by both before the test starts. The host
organisation receives it for information.

Goal: the host organisation states what the tests are to show. To be completed in
the instance.

Result after the test: a recommended outcome per scenario that respects the
principles of the host organisation (Table 1 no. 3). Options:

- implementation under current law
- implementation with adjustments (procedure or ordinance)
- clarification in guidance
- development of an industry standard
- no implementation of the approach

**Completed by:** participant. Confirmed by DIDAS and the participant; the host
organisation receives it for information.

| Field | Entry |
|---|---|
| Participant (company or organisation, registered office) | |
| Scenario | values from the configuration of the instance |
| Version, date (changes in text form) | |
| Reference | participation terms of the instance, Annex A |

| Confirmation in text form | Name | Function | Date |
|---|---|---|---|
| DIDAS | | | |
| Participant | | | |
| Host organisation (for information) | | | |

## Table 1 Areas of the test plan

**Completed by:** participant.

The participant completes the column "Participant's entries" before the test
starts. Answer the questions in the column "Area" briefly and concretely; the
column "Points to consider" is not exhaustive. Complete every number; mark those
that do not apply with "n/a" and a reason. With several scenarios or approaches,
separate the entries per case. Refer to documents with link and version. Table 1a
only for an industry standard. After the test, the tables are updated with the
result.

| No. | Area | Points to consider (not exhaustive) | Participant's entries |
|---|---|---|---|
| 1 | **Subject and procedure:** which procedures are tested in which channels, and which assumption is the test to confirm? *Enter:* scenario and channel; procedure; issuer and source of each requested claim; wallet; test question. Per approach if there are several. Technical details in the section Review checkpoints. | Point in time of the check per channel. Procedures: e-ID online or on site (generic verifier of the Confederation, check app under Art. 9 BGEID), private credential, identity document shown to staff, third-party provider; several approaches can be compared. Wallet: e-ID only in the swiyu wallet, third-party wallets for other credentials; credentials under the sector governance framework; conformity with BGEID and the Swiss Profile. Trust flow mapping with governance swimlane and link (section Iterative trust flow mapping); use case in the [DIDAS use-case repository](https://didas-swiss.github.io/use-case-repository/). | |
| 2 | **Period and stages:** when does which stage run, and what has to be ready beforehand? *Enter:* stages with start, expected end, milestones; dependencies with persons responsible. | Test period of the instance; stages, e.g. integration, test with test credentials, test with a test group, evaluation. Dependencies: sandbox access, onboarding in the base and trust registries, suppliers, third-party wallet for credentials other than the e-ID; version of the Swiss Profile and of the sandbox of the Confederation. | |
| 3 | **Principles of the host organisation:** how does the procedure meet the principles, and where are there conflicts? *Enter* in Table 1b. | See Table 1b. | |
| 4 | **Parties and responsibilities:** who takes part, who is responsible for what, and which rules apply or should apply? *Enter:* parties with role per stage and contact person; third-party providers; rules, credentials and claims that are expected to be needed. | Participant, suppliers, issuer, wallet provider, project team. Joint participation with other participants and industry or professional bodies: one test plan per participant, shared parts recorded identically, each decides which entries it keeps to itself. Third-party providers: selection, contract, ongoing control; the legal obligation stays with the participant. Duties of care as verifier (Art. 23 BGEID): section Review checkpoints, row Verifier governance and compliance. With a private credential: draft of a sector governance framework (Table 1a); practice statements; information security (e.g. ISO/IEC 27001). | |
| 5 | **Processes and operation:** how does the test run, how is the check documented, and how is operation ensured? *Enter:* process per stage; content and retention period of the check log; persons who could be responsible for operation. | Q&A session and collaboration platform (this instance); answers to questions of the project team within 5 working days. Evidence for enforcement authorities: description of the system and the data collected; check log and deletion per section Review checkpoints. Availability, change and version management, incident management, staff training, customer support. | |
| 6 | **Test group (optional):** is a test group involved? *Enter:* yes or no; if yes, composition, size, recruitment and personal data processed. | Own test group or a group shared with participants testing the same procedure; information, consent, deletion after the end of the test unless a retention duty applies. Federal Act on Data Protection (FADP). Real personal data only with an approved [test concept for personal data](test-concept-personal-data.md). | |
| 7 | **Metrics:** what is the test measured against? *Enter:* metrics chosen from the section Metrics with baseline and target; reason for metrics left out. | Baseline and targets before the test starts; success criteria per test question. | |
| 8 | **Risks:** which risks are expected, and when is the test stopped? *Enter:* risks with measure; thresholds for stopping; fallback. | Outage of verifier or registry, compromised keys, sharing or misuse of credentials; entry in the risk register of the sandbox; incidents reported within 24 hours; interruption and return to the previous check procedure. | |
| 9 | **Exit plan:** how is the test to end? *Enter:* procedure for completion, stop and transfer to operation; duration and persons responsible for the return to the previous procedure. | Return to the previous procedure without interrupting the sales channel and without disadvantage for customers; requirements for continued operation after the test; further tests in the sandbox of the Confederation. | |
| 10 | **Communication:** who is informed when and how? *Enter:* information to test persons; planned public statements. | Public naming per the confirmation of participation; publication of front-end flows, without brand and logo where naming was not agreed; review before publication within 10 working days. | |
| 11 | **Joint review with DIDAS:** when and in which form? *Enter:* proposed cadence, final review and dates per form. | Metrics weekly; check-ins every two weeks; review of the settings per section Review checkpoints, e.g. per stage or after milestones (section Joint review). | |
| 12 | **Deviations from current law:** are deviations needed? *Enter:* "none" or the deviation with reasons. | Describe and justify conflicts and extensions. | |
| 13 | **Next steps:** what is to follow the test? *Enter:* intended outcome per scenario (introduction) and next steps. | Handover to operation; extended test; contribution to governance and standards of the industry; industry standard: Table 1a. | |

## Table 1a Industry standard (if developed)

**Completed by:** participant; for joint work, identical entries of all parties.

Complete only if an industry standard or a sector governance framework is developed
during the test. Participation is voluntary and open to all market participants;
every company is free to apply it.

| Area | Points to consider | Participant's entries |
|---|---|---|
| **Subject** | which credential for which scenarios and channels; relation to the e-ID | |
| **Parties** | participants, industry and professional bodies; access for further market participants | |
| **Governance** | trust rules, recognition and withdrawal of issuers and wallets, list management, supervision, change procedure | |
| **Technical profile** | format, protocols and status check per the Swiss Profile; binding; request only of the claims the check needs | |
| **Schema** | type and version of the credential (vct); attributes with data type; selectively disclosable and always visible fields; issuer metadata, validity and status reference; display in the wallet (OCA); relation to existing schemas, e.g. the e-ID; publication, versioning and change procedure; need for a new schema signalled in the [DIDAS use-case repository](https://github.com/DIDAS-swiss/use-case-repository/issues/new?template=credential-signal.yml) | |
| **Competition law** | code of conduct for the safe space; no agreements on prices, conditions or suppliers | |
| **Status and next steps** | draft, test result, open questions; transfer after the test | |

## Table 1b Assessment per principle

**Completed by:** participant.

For Table 1 no. 3. Before the test starts, as the participant's provisional
self-assessment: the expected fulfilment per principle; conflicts between
principles and deviations with reason and measure. After the joint review (section
Review checkpoints), the assessment is updated with the result.

The host organisation enters its principles and guardrails in the instance.

| Principle or guardrail | Fulfilment (provisional self-assessment) | Conflicts, deviations |
|---|---|---|
| reliable: the check establishes the fact reliably from the credential presented; binding to holder and device | | |
| data-minimising: privacy by design and by default, decentralised storage; only the claims the check needs; checks cannot be linked; purpose limitation (Art. 1 para. 2 let. a BGEID) | | |
| no one is excluded: a way for persons without e-ID, without a suitable credential or without a smartphone | | |
| future-proof: open standards per the Swiss Profile; interoperability considered | | |
| [principle of the host organisation] | | |

## Metrics

**Completed by:** participant (baseline, target, result with evidence).

The metrics serve the evaluation of the test; targets and success criteria are not
an approval and do not prejudge legislation. Choose per scenario; values separately
per procedure and channel. Delivered weekly in aggregated form.

| Metric | Definition | Unit | Baseline | Target | Result and evidence |
|---|---|---|---|---|---|
| Confirmation rate | share of checks with a valid credential that are confirmed at the first attempt | % | | | |
| False rejection | checks with a valid credential that are rejected; reason: status, registry, binding, wallet, network, operation | % | | | |
| False acceptance (test cases) | accepted test cases that have to be rejected: revoked or expired credentials, issuer not recognised, reused presentation (replay), shared credentials | number | | 0 (binding, status and registry checks, section Review checkpoints) | |
| Drop-out rate | checks started and not completed; per step (wallet call, consent, result) and reason where known | % | | | |
| Check duration | median and 90th percentile from start to result | seconds | | | |
| Fallback rate | share of checks done another way than the one tested (e.g. document shown to staff); reason | % | | | |
| Disclosed attributes | number of attributes that reach the verifier; metadata sent along (e.g. issuer, status reference, validity) listed separately | number, type | | | |
| Support cases and complaints | customer reports on the check; per category (onboarding, wallet, check, data protection) | number per week | | | |
| Technical errors | error codes per category, including failed status, registry and binding checks | number per week | | | |
| Integration effort | effort of the participant for integration and onboarding, qualitative or estimated; mark estimates as such; shared with other participants only in aggregated form | person-days | | | |
| Misuse and security | attempts to bypass the check detected during the test, e.g. sharing of device or credential, relay of the request (forwarded QR code), forged or manipulated wallet; security incidents, e.g. compromised keys, manipulation or outage of the verifier. Per case: detected or successful, measure | number per week (detected / successful) | | 0 successful bypasses | |
| Onboarding | per role (customer, issuer, verifier): share of completed onboardings, duration (median) and drop-outs per step; with a private credential up to issuance (section Review checkpoints, onboarding) | %, minutes | | | |
| Deletion | share of checks for which the deletion of the check data is demonstrated (section Review checkpoints) | % | | 100 % | |
| Availability | availability of verifier, registry and status list; number of checks without network connection and their result | %, number | | | |
| Customer satisfaction | rating of the check by the test group, e.g. comprehensibility and effort; only with consent (Table 1 no. 6) | scale, number of answers | | | |

## Joint review

**Completed by:** participant (how, when).

| Form | Content | How | When |
|---|---|---|---|
| Metrics | values per section Metrics, released by the participant | | |
| Review of the settings | settings per section Review checkpoints, in the test or sandbox environment. As needed: state of the trust flow mapping, architecture and interfaces, operating and incident processes | | |

Data on the negative list of the participation terms is not shown.

## Iterative trust flow mapping

**Completed by:** participant.

For Table 1 no. 1. High level at the start, deepened and updated during the test;
roles, credentials, systems and data flows in the current and target state, with a
governance swimlane. State per stage in the joint review.

| Trust flow mapping · version, date · link to the flow in the [DIDAS Trust Flow Diagram Repository](https://github.com/DIDAS-swiss/Trust-Flow-Diagram-Repository) or a whiteboard: [link] |
|---|
| |

## Review checkpoints (not exhaustive; joint review)

**Completed by:** DIDAS (result of the joint review); the participant shows the
settings.

The participant and the project team review the settings together in the test or
sandbox environment, without handover or copy. Record the result per stage.

| Checkpoint | Points to consider | Result of the review (DIDAS) |
|---|---|---|
| **Requested data** | requested attributes (selective disclosure per SD-JWT VC); match with the verifier's entry in the trust registry; metadata sent along | |
| **Stored data** | what is stored where and for how long; check log without personal data; no facial images or biometric data | |
| **Deletion** | deletion of the check data after the check, demonstrated in the joint review | |
| **Verifier governance and compliance per verification use case** | per verification use case (channel, procedure, credential): purpose and necessity of the requested data (Art. 23 para. 1 BGEID); duties of care; information on the data request under the implementing ordinance; responsible body and contact person; practice statement of the verifier; handling of rejections and errors; change management of the settings | |
| **Trust and status** | recognised issuers and wallets (trust lists: admission, withdrawal, update); check of signature, entry in the base and trust registries (Art. 2 and 3 BGEID) and revocation status (token status list in the base registry, Art. 2 para. 1 let. d BGEID); currency; behaviour without network connection | |
| **Binding and keys** | holder binding and device binding, keys in the secure storage of the device; protection against sharing of credentials; duties of care of the holder (Art. 22 BGEID); key management of verifier and issuer (generation, storage, rotation, revocation, recovery) | |
| **Wallet and issuance** | settings for holding and issuance (format, validity, batch issuance); version of the Swiss Profile | |
| **Data flows to third parties** | feedback to issuer, wallet provider or third-party provider; linkability of checks (e.g. batch issuance, status check without feedback to the issuer); decentralised storage | |
| **Onboarding** | per role (customer, issuer, verifier): steps, duration, prerequisites, drop-outs; with a private credential the identity check before issuance, where needed also with foreign identity documents; handover to issuance | |
| **Components and conformity** | generic issuer and generic verifier of the Confederation or own components; conformity with the Swiss Profile (SD-JWT VC, OpenID4VCI, OpenID4VP, did:webvh); with a third-party wallet: provider, version, formats and protocols | |
| **Integrity of the whole flow** | transitions between onboarding, issuance, holding, presentation, check and documentation: no media breaks; protection against replay; handover of the check result to the business process, linked to the transaction; documentation per transition; comparison with the final trust flow mapping | |

BGEID: Federal Act on Electronic Identity and Other Electronic Credentials (e-ID Act).
