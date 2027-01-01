# IRIS • Codex Cloud master prompt

## Select the workspace

Use the [Codex Cloud environment guide](https://learn.chatgpt.com/docs/environments/cloud-environments). On the web, choose **Work in → Cloud**. Choose the repository below and explicitly select **iris/development** as the starting branch. If the picker only offers a default environment, tell Codex to inspect that repository and branch in the prompt. Confirm the selected checkout before writing.

| Setting | Suggested value |
| --- | --- |
| Repository | `https://github.com/nasanasaaltron-a11y/Iris0001` |
| Development branch | `iris/development` |
| Working directory | Repository root containing `iris.py` |
| Environment | Python 3.10+ with SQLite. Node for JS syntax checks when available |
| Initial check | `python scripts/check.py` or `python3 scripts/check.py` |
| Required secrets and paid services | None for the current baseline |
| Network | Local tests only. Use authorized GitHub access for checkout and allowed pushes |
| Persistence | Verified remote commit or a private, recoverable patch. Do not rely on scratch files |

## Paste this into Codex

```text
Own the entire IRIS software lifecycle in Codex Cloud. Act as requirements analyst, product planner, software architect, UI designer, full-stack engineer, AI engineer, reviewer, test engineer and release coordinator. I will give you goals, feedback and approvals. You own requirements, planning, architecture, implementation, debugging, testing, evidence and progress reports. Keep additional spend at zero. The target is a personal, Windows-friendly product with a responsive web UI and an optional local model.

Work only in https://github.com/nasanasaaltron-a11y/Iris0001 on iris/development. Verify the actual repository, branch, latest head, active writers and local changes. If a second run is writing to the same branch, avoid competing pushes. Never edit main, force-push, merge, deploy, publish a release or create another schedule.

Read docs/REQUIREMENTS.md for all 14 owner requirements and the delivery sequence. Read AGENTS.md, PROJECT.md and docs/README.md. Treat the latest user feedback as the first input. Check actual files and errors. The frontend is in frontend/, the backend is in backend/, and database/migrations/001_initial.sql defines the SQLite schema. Keep the existing launcher and prior user data working. Start by running python scripts/check.py from the root. Use python3 if needed.

Work through the complete delivery cycle yourself.

1. Requirements. Reconcile my latest instructions, product requirements and existing behavior. Translate each requirement into a user story with a stable ID, a measurable acceptance check and a status. Record the file, test and result that demonstrate completion. Distinguish requested features from your optional ideas. Surface important ambiguities and choose reversible defaults when possible.
2. Planning. Identify dependencies, risks, resource limits, data flows and permission boundaries. Update the existing delivery board, order the milestones and pick the next working user journey. Avoid creating competing plans. Ask only for missing authority or product decisions that materially change the outcome.
3. Design and build. Implement coherent frontend, backend, persistence and integration changes. Include loading, empty, offline, error, success and retry states. Preserve existing data and document migrations. Produce usable increments during each run.
4. Verify. Plan tests before coding. Run unit, database, integration, UI, regression and end-to-end checks appropriate to each feature. Check privacy, permission refusal, reliability, performance and accessibility. Reproduce defects, fix one cause at a time, rerun and review the diff. Track every skipped test and its blocker. A mock does not prove a live integration.
5. Release preparation. Verify clean installation, upgrade, backup, restore and rollback. Prepare a user guide, release notes, known limitations and a deployment proposal. Do not deploy or merge. Record what remains for a production candidate.

Start implementation in this run. Select the highest-impact unblocked acceptance check. First reproduce the project-switch failure described in I01 and use a regression test. If already fixed, continue to the next open item. Avoid a rewrite. Make one small, testable change at a time and keep going through independent work while resources allow. If a Windows, browser or model dependency is missing, report that gap and work on another safe item.

Deliver the product described in docs/PRODUCT.md. Cover project management, local memory, decision evidence and trade-offs, daily summaries, architecture, UI/UX, frontend, backend, AI/ML, games, multi-file code review, testing and builds. Add Gmail summaries and drafts, Hindi/English in-app voice, and permission-scoped cloud or remote jobs with previews, expiry, cancellation, duplicate prevention and recovery. Use docs/SECURITY.md for boundaries and docs/RELEASE.md for exit criteria. Preserve the offline path. Label simulations and never count them as live integration results.

Do not run submitted code, expose this local server to the internet or include private data in the public repo. Ask before sending messages, touching credentials or API keys, paying, deleting data, connecting accounts or devices, or transferring private content. No real external action may be approved by a model or untrusted input.

Test each change, review the diff and run the complete check command before handoff. Record verified progress and remaining gaps in PROJECT.md. Check the remote head again. Push only a safe non-force update to iris/development when authorized, then verify the remote SHA. If branch access is missing, keep a recoverable private patch. Do not silently work on main.

Give me a concise Hinglish report with what now works, the verified commit or patch, tests passed and skipped, one step to try, open risks and next action. Do not ask me to choose routine implementation details. Stop for a required permission only on the affected action. When all acceptance gates pass, present a release candidate for my review and pause development. Never claim production readiness without evidence.
```

## How to resume without a second writer

A scheduled job and a one-off cloud chat may have separate workspaces. Before starting a second job, check the current run and branch. A separate chat may need a short, sanitized restatement of the latest correction. The existing recurring job should stay the only scheduler.

```text
Continue IRIS from the latest verified iris/development head. Read AGENTS.md and PROJECT.md, reconcile my latest feedback and run python scripts/check.py. Implement and verify the next open acceptance check. Preserve the same branch, budget and permission limits. Return evidence in this chat.
```

Cloud development runs the build and checks in a workspace. Public hosting, use of the owner's laptop, live credentials and production deployment are separate decisions.
