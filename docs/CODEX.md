# Codex assignments and daily handoff

Use the [cloud prompt](CODEX-CLOUD.md) to start. The [work queue](../PROJECT.md) controls priority, and [AGENTS.md](../AGENTS.md) defines branch boundaries. A scheduled run works on source. It does not automatically gain access to desktop files, local app feedback or live services.

## Next three assignments

### 1 · Recover a failed project switch

Read `switchTo` and `refresh` in [app.js](../frontend/app.js). The target ID is committed before its data has loaded. Test a delayed response and an unsuccessful response, including a retry. Establish one coherent state change for the project ID, visible list, editor, conversation and stored selection. Preserve the original workspace on failure. A late response must never replace a newer selection. Include a test that detects data from project A appearing in project B.

### 2 · Exercise the complete review flow

Use a disposable data directory. Start the actual app and check the parking example at full and narrow widths. Save, select a line, attach feedback, make a task, restart and reopen. Add an automated browser test when a supported browser is available. Keep the standard-library application independent of test-only browser tooling. Record exactly which platforms were tested.

### 3 · Distinguish finished and interrupted model replies

Use fixtures for unavailable service, invalid JSON, missing text, remote model metadata, cancellation and length-limited output. Check [assistant.py](../backend/assistant.py) against the actual installed Ollama version before interpreting completion fields. A partial answer must be identified to the user and excluded from completed decisions. Preserve the draft on retry. Keep offline review working.

## Recurring work

1. Read the latest authorized feedback and check if another writer is active. Compare the checkout with the remote. Start with the smallest reproducible failure.
2. Implement and run the narrowest useful tests. Add follow-up work only when it addresses the current outcome. Continue to an independent task if the current one needs permission.
3. Run `python scripts/check.py`. Inspect changed files, generated files and any deployment triggers. Use sanitized fixtures for evidence.
4. Confirm that the branch has not diverged. Push only to the authorized development branch. Verify its head before reporting success. If no remote write is possible, preserve a private patch plus its base commit and test result.
5. Use the [report template](TEMPLATES.md). Identify the next concrete task, explain the risk and tell the user what to try. Keep the report inside the approved chat.

## Feedback routing

A note entered in the local feedback dialog stays in the local database. To route a defect to a cloud run, give a sanitized reproduction in its chat. Never copy actual source, private correspondence or credentials into a public issue. A closed issue requires a reproducer and a verified fix.

## Stop conditions

Respect an explicit stop request, preserve completed work and report any running job. When release evidence is complete, present the candidate for review. If authorization to publish is missing, stop at that boundary. Do not create duplicate schedules or assume that a recurring job executes continuously.
