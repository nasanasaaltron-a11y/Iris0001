# IRIS delivery board

**Current stage — local prototype.** The evidence for the first implementation is in [Baseline checks](docs/EVIDENCE.md). The [requirements map](docs/REQUIREMENTS.md) connects the fourteen user goals to the queue. The product requirements and completion criteria are in [Product](docs/PRODUCT.md) and [Release](docs/RELEASE.md). An implementation checkmark does not imply verification on Windows.

## Implemented

- [x] Local Python static review with line references and a preview that does not save.
- [x] Project-scoped reviews, editable feedback, tasks, and conversation storage in SQLite.
- [x] Loopback web app, Windows launcher and an optional Ollama adapter. Model tests use a simulated service.

## Delivery queue

Pick a task after checking current feedback. Work on the first unblocked item. Keep IDs stable when closing items and record evidence without private data.

| ID | Priority | Deliverable | Acceptance check |
| --- | --- | --- | --- |
| I01 | P0 | Project switch that recovers from a failed load | Delay and fail the second load. The old project's data never appears under the new project. Retry works and unrelated edits survive. |
| I02 | Done | Regression for invalid module-level control flow. Verified by Checks.test_return_outside_function | `return 1` at module level produces a line-1 diagnostic. A valid function containing the same return stays clean. Submitted text never executes. |
| I03 | P0 | Reproducible browser journey and clean Windows launch | Complete [T01–T04](docs/TESTING.md) with desktop, narrow layout and keyboard evidence. Record Windows separately. |
| I04 | P0 | Trustworthy model responses and offline behavior | Exercise missing, busy, timed out, malformed and truncated replies with doubles. Mark incomplete output. Run the [real model checks](docs/AI.md) on approved hardware when available. |
| I05 | P1 | Bounded history and consistent task creation | Prove paging has no gaps or duplicates. Two near-simultaneous requests for the same linked finding produce one task. |
| I06 | P1 | Project decisions, priorities and daily summary | A decision retains evidence, alternatives and outcome. Summary includes only that project's current data and labels missing information. |
| I07 | P1 | Review more than a single Python snippet | Review a small multi-file change with paths, line evidence and severity. Include representative UI, server, ML and game cases in [Product](docs/PRODUCT.md). |
| I08 | P1 | Permission checks and controlled project builds | Denied, expired and changed requests never execute. Approved jobs are isolated, cancellable and produce exit evidence. |
| I09 | P1 | Mail assistant | Local drafts work offline. With separately approved integration, verify read, preview, refusal, send confirmation and revocation. |
| I10 | P1 | Two-way voice | Demonstrate Hindi and English, interrupted playback, denied microphone, and text fallback. |
| I11 | P1 | Remote jobs, cloud fallback and recovery | With a scoped target, verify disconnect, resume, expiry, cancellation and duplicate prevention. |
| I12 | P0 before release | Recovery, privacy and release validation | Complete [release gates](docs/RELEASE.md) and present evidence for review. |

## How to continue

The next self-contained backend task is **I04**. The first browser-equipped run should reproduce **I01** and run **I03**. If requirements change, adjust the affected completion check and preserve outstanding features. See [Codex assignments](docs/CODEX.md) for the starting prompts.
