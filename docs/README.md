# IRIS handbook

**Start here.** IRIS currently reviews individual Python snippets, keeps project records and offers optional chat with a locally installed model. Controlled execution, connected mail, remote operation and voice are proposed capabilities.

| If you want to… | Open |
| --- | --- |
| Start a complete development run in Codex Cloud | [Copy the master prompt](CODEX-CLOUD.md) |
| Try the app on a Windows laptop | [Quick tour in Hinglish](USER-GUIDE.md) |
| Decide what to implement today | [Delivery board](../PROJECT.md) and [Codex assignments](CODEX.md) |
| Match all 14 owner requirements to acceptance checks | [Requirements and engineering plan](REQUIREMENTS.md) |
| Understand the user and scope | [Product requirements](PRODUCT.md) |
| Change a screen or user flow | [Interface and accessibility](UX.md) |
| Locate logic, boundaries or design decisions | [Architecture](ARCHITECTURE.md) |
| Call the local service | [HTTP contract](API.md) |
| Change SQLite or plan a migration | [Data model](DATA.md) |
| Tune local inference or compare answers | [Model behavior and evaluation](AI.md) |
| Inspect the offline classifier and advisory specialists | [Classifier](LOCAL-MODEL.md) and [specialist profiles](AGENTS-DESIGN.md) |
| Plan Gmail, voice, remote execution and future tools | [Integration designs](INTEGRATIONS.md) |
| Check permissions and risks | [Security and privacy](SECURITY.md) |
| Plan a regression check or user acceptance test | [Test plan](TESTING.md) |
| Check what has actually been run | [Baseline evidence](EVIDENCE.md) |
| Start, diagnose, back up or recover | [Operations](OPERATIONS.md) |
| Evaluate production readiness | [Release checklist](RELEASE.md) |
| Report progress, bugs, changes or decisions | [Templates](TEMPLATES.md) |

## Reading conventions

**Current** describes the code in this branch. **Proposed** identifies work that still needs implementation or explicit authorization. A test plan is a list of checks to run. Only evidence records describe a completed run.

[AGENTS.md](../AGENTS.md) governs repository work. Update the contract together with any API or database change. Keep a single work queue in PROJECT.md. An external scheduler starts the development job. These Markdown files do not install anything or grant access.
