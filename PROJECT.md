# IRIS delivery board

**Current stage — local prototype.** The evidence for the first implementation is in [Baseline checks](docs/EVIDENCE.md). The [requirements map](docs/REQUIREMENTS.md) connects the fourteen user goals to the queue. The product requirements and completion criteria are in [Product](docs/PRODUCT.md) and [Release](docs/RELEASE.md). An implementation checkmark does not imply verification on Windows.

## Implemented

- [x] Local Python static review with line references and a preview that does not save.
- [x] Project-scoped reviews, editable feedback, tasks, and conversation storage in SQLite.
- [x] Loopback web app, Windows launcher and an optional Ollama adapter. Model tests use a simulated service.
- [x] Fourteen selectable advisory specialist profiles and an offline trained category suggestion. The classifier and profile instructions do not grant tool access or prove completion of their requirements.

## Delivery queue

Pick a task after checking current feedback. Work on the first unblocked item. Keep IDs stable when closing items and record evidence without private data.

| ID | Priority | Deliverable | Acceptance check |
| --- | --- | --- | --- |
| I01 | Verified locally | Project switch that recovers from a failed load | Delay and fail the second load. The old project's data never appears under the new project. Retry works and unrelated edits survive. |
| I02 | Done | Regression for invalid module-level control flow. Verified by Checks.test_return_outside_function | `return 1` at module level produces a line-1 diagnostic. A valid function containing the same return stays clean. Submitted text never executes. |
| I03 | Browser passed, Windows open | Reproducible browser journey and clean Windows launch | Complete [T01–T04](docs/TESTING.md) with desktop, narrow layout and keyboard evidence. Record Windows separately. |
| I04 | P0 | Trustworthy model responses and offline behavior | Incomplete replies are rejected. A synthetic classifier evaluation is recorded in [local model](docs/LOCAL-MODEL.md). Exercise remaining failure cases and real Ollama checks on approved hardware. Specialist prompts are not trained language models. |
| I05 | P1 | Bounded history and consistent task creation | Eight concurrent requests for a linked finding return one task. Prove paging has no gaps or duplicates. |
| I06 | P1 | Project decisions, priorities and daily summary | A decision retains evidence, alternatives and outcome. Summary includes only that project's current data and labels missing information. |
| I07 | P1 | Review more than a single Python snippet | Local API preview covers multiple files with paths, line evidence and severity. Add browser access and persistent multi-file reviews, then verify representative UI, server, ML and game cases in [Product](docs/PRODUCT.md). |
| I08 | P1 | Permission checks and controlled project builds | Denied, expired and changed requests never execute. Approved jobs are isolated, cancellable and produce exit evidence. |
| I09 | P1 | Mail assistant | Local drafts work offline. With separately approved integration, verify read, preview, refusal, send confirmation and revocation. |
| I10 | P1 | Two-way voice | Demonstrate Hindi and English, interrupted playback, denied microphone, and text fallback. |
| I11 | P1 | Remote jobs, cloud fallback and recovery | With a scoped target, verify disconnect, resume, expiry, cancellation and duplicate prevention. |
| I12 | P0 before release | Recovery, privacy and release validation | Complete [release gates](docs/RELEASE.md) and present evidence for review. |

## How to continue

The next self-contained backend task is **I04**. Repeat I01/I03 with `python scripts/browser_check.py` after UI changes. Run T01 on Windows separately. If requirements change, adjust the affected completion check and preserve outstanding features. See [Codex assignments](docs/CODEX.md) for the starting prompts.

## Implementation plan and engineering decisions

[Scope and measurable criteria](docs/REQUIREMENTS.md) · [Design](docs/ARCHITECTURE.md) · [Verification](docs/TESTING.md). Keep one queue and use the existing I numbers. The steps below refine the queue. They do not create recurring work.

| Milestone | Executable work and relevant files | Exit check |
| --- | --- | --- |
| 1 · Restore trust | I01/I03 regression first in `scripts/browser_check.py`, then commit the entire candidate project snapshot in `frontend/app.js`. I04 constrain and measure `backend/assistant.py` and local inference. | Run the switch journey before and after. Exercise offline and interrupted model contracts. Run T02–T05 at three widths. Record T01 and real-model evidence separately. |
| 2 · Project intelligence | I05 migrate via `backend/storage.py`, serialize linked tasks and page/search records. I06 store decision outcomes, priorities and checkpoints, compute daily reports and architecture options. I07 add bounded multi-file static review. | Unit tests use simultaneous requests, mixed projects, more than two pages and negative rules. Restart a populated database. Browser tests reopen decisions, work and source evidence. |
| 3 · Controlled work | I08 build immutable proposal and approval transitions. Introduce trusted templates for UI, API and game samples in `backend/studio.py`. Only approved, identical recipes can run in a scratch directory. | Exercise an actual red/green test cycle and ZIP validation. Run browser and service checks against generated examples. Test denial, replay, timeout and interruption. |
| 4 · Opt-in connections | I09 separate offline drafts from provider access. I10 enable local voice with interruption and fallback. I11 require a registered target, scoped transport, cancellation and reconciliation. | Prove fail-closed behavior without credentials. Record provider, microphone, voice and machine results only after approved tests on those systems. |
| 5 · Recovery and distribution | I12 verify migrations, SQLite backup, side-by-side recovery, repeatable packaging, startup, privacy and performance. Update guides, traceability, evidence and release notes. | Run `python scripts/check.py`, browser suite, clean extraction, previous-version rehearsal and review of staged files. Compare remote head before and after a fast-forward push. |

For each deliverable add a focused failing regression, confirm the cause, implement the smallest coherent change, rerun the regression and project suite, review the patch and commit the verified paths. Review delayed callbacks, concurrent writers, older database copies, incomplete responses and downstream actions after approval changes at each boundary.
