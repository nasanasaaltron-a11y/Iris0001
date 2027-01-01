# Requirements and engineering plan

Use these stable IDs for the owner's original needs. [PROJECT.md](../PROJECT.md) is the work queue. Keep test evidence in [EVIDENCE.md](EVIDENCE.md). Partial means a related component exists but the entire scenario has not passed. A conversation mode alone cannot close a feature.

| ID | As the user I want to… | Current coverage | Prove completion by… | Work |
| --- | --- | --- | --- | --- |
| R01 | Manage Gmail with my permission | Pending. Draft mode only generates text | Summarize an authorized fixture thread, edit a draft, reject sending, then verify a separately approved real integration and revocation | I09 |
| R02 | Organize independent projects | Partial. Project, task and review storage | Show isolation, failed-switch recovery, searchable history, priorities and a restart-safe summary | I01, I05, I06 |
| R03 | Build and fix frontend features | Partial. Browser UI and Engineering guidance | Propose a component change in an authorized project, show the diff and verify desktop and narrow layouts | I03, I07, I08 |
| R04 | Build APIs and database changes | Partial. Local backend and versioned storage | Produce a contract, implementation, negative tests and a reversible upgrade for an approved sample service | I07, I08, I12 |
| R05 | Develop and evaluate AI or ML features | Partial. Local model adapter | Compare an actual candidate with a baseline on held-out examples, with quality, time, memory and limits recorded | I04, I07 |
| R06 | Develop original games | Pending implementation. Engineering mode can advise | Change an approved original prototype, verify controls, restart and frame-independent motion | I07, I08 |
| R07 | Review changes with actionable evidence | Partial. Python rules plus advisory chat | Identify the path, line, severity, consequence, correction and regression test for a multi-file defect without running pasted code | I02, I07 |
| R08 | Make explainable decisions | Partial. Decision mode | Save the selected option, rejected options, evidence, assumptions and later outcome for that project | I06 |
| R09 | Design architecture | Partial. Existing architecture guide and chat | Generate a component and data-flow proposal for a new constraint, compare alternatives and identify migration risks | I06, I07 |
| R10 | Design usable interfaces | Partial. Design mode | Demonstrate a prototype, loading and error states, keyboard access and layout checks with real evidence | I03, I07 |
| R11 | Test changes and fix defects | Partial. IRIS has automated tests | Reproduce a defect in an approved project, show the failing test, apply one fix, rerun and retain the evidence | I07, I08 |
| R12 | Build and package software | Pending controlled user-project builds | Run an approved isolated build, verify artifact and exit code, test interruption and recover cleanly | I08, I12 |
| R13 | Talk to IRIS in a call | Pending | Complete a two-way Hindi and English in-app conversation with interruption and text fallback. Confirm phone-network scope independently | I10 |
| R14 | Work on cloud or remote devices with permission | Pending inside IRIS. Cloud development is separate | Select an authorized machine and task. Reject expired permission, reconnect once, cancel and verify the final state | I11 |

## Delivery sequence

1. **Foundation.** Confirm the clean startup, data migration, project isolation, review and real local inference path. Keep the app useful offline.
2. **Project intelligence.** Add durable decisions, a daily summary, relevant project context and multi-file review. Prefer searchable SQLite records until evaluation demonstrates a retrieval gap.
3. **Controlled work.** Build a permission check and an isolated job mechanism before adding actions that change files or contact providers.
4. **Integrations.** Add selected mail access, in-app voice and one remote worker at a time. Keep dry runs visible. Allow the user to revoke access.
5. **Release.** Rehearse upgrades and rollback and close [all release checks](RELEASE.md). Give a candidate to the user for acceptance.

For each change, identify the requirement ID, acceptance scenario, dependency, files affected, test and observed result. Link the evidence before moving any requirement to verified. Record new owner feedback as additional criteria. Do not change scope silently.
