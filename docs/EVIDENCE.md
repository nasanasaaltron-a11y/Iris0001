# Verification record

**Development workspace · 2 January 2027 IST**

This record covers the repository reorganization and first schema migration. The pre-change implementation was [fc5fe2c](https://github.com/nasanasaaltron-a11y/Iris0001/commit/fc5fe2c873895381dcf0768679f539d830c04dae). The working environment used Python 3.12.16 and Node 24.24.0 on Linux.

| Check | Observed result |
| --- | --- |
| Original Python suite | 16 tests passed |
| New regression before PY108 | A top-level return produced an empty list. The focused test failed |
| Updated Python suite | 22 tests passed, including syntax scope, readiness and storage compatibility |
| `node --check frontend/app.js` | Passed syntax validation |
| `python scripts/check.py` | Passed static asset requests, readiness, review, feedback, task link, project separation, cold database copy and restart |
| API exercise with synthetic data | All ten actions returned expected shapes. Discovery and chat used simulated responses |
| Baseline upgrade | A database produced by the original code retained a linked task and feedback after upgrade |
| SQLite checks on copied data | Integrity returned ok and the foreign key check returned no rows |
| Parking example | PY101 on line 1, PY103 on line 7, PY102 on line 8 |

## Earlier evidence gaps

The earlier cloud browser could not open the loopback preview. Browser layout, keyboard behavior, actual Android use, Windows launcher execution and real Ollama inference remain unverified. There is no measured production capacity, verified live mail, voice or remote execution. The release gate remains open.

Repeat checks against the exact commit being evaluated. Append new evidence only when it changes readiness. Keep full raw logs and private user data out of the public repository.

## Browser regression · 2 January 2027 IST

The starting revision `5f63197` passed 22 Python tests and the loopback preflight on Linux with Python 3.12.14 and Node 24.22.3. The first sandboxed attempt denied sockets. Running the same checks with loopback allowed passed. On that starting UI, holding project B's request in Chromium reproduced the premature persisted project ID. The fixed `project_switch` scenario passed with delayed, failed, retried, superseded and cancelled selection. A test intercepts one response to inject HTTP 503.

`python scripts/browser_check.py` passed T02–T05 in headless Chromium 156.0.8078.79 with Playwright 1.62.0. The parking journey used real keyboard navigation at 1440, 768 and 360 CSS pixels, verified the selected source, task and feedback, then reopened the same disposable SQLite data after restarting the loopback server. T05 used desktop width. These are Linux browser measurements. Physical devices, assistive technology and T01 remain separate checks.

## Additional regression checks

A simulated model response with a length stop, missing completion metadata, or another unconfirmed stop reason previously returned text as if complete. The new tests reject those responses and verify no exchange is saved. A confirmed stop returns its text. These are test doubles, not a live Ollama verification.

Eight concurrent linked-task requests previously returned seven distinct IDs in the observed reproduction. The focused regression passed after serializing the lookup and insert in one SQLite transaction. History paging remains open.

The multi-file review module was exercised with synthetic Python, JavaScript, HTML and CSS inputs, including linked HTTP method evidence and invalid paths. Its local preview API validates project ownership and does not create a saved review. These checks do not demonstrate a browser workflow or arbitrary-language correctness.

## Offline specialist routing

The local multinomial Naive Bayes classifier trains on 56 handwritten synthetic examples and evaluates on 24 separate synthetic examples. The observed result was 13 correct, 11 abstentions and no incorrect predictions among the non-abstentions. A majority-class baseline correctly labeled 3 of 24. The set is small and shares vocabulary and scenarios with training, so these numbers do not establish real-world or Hindi performance. Memory usage and target-hardware performance were not measured. The 14 specialist profiles are fixed prompts, not trained models or autonomous agents.

Specialist integration tests use a simulated Ollama response. No real language model was trained or tested. A headless Chromium check confirmed offline selection, suggestions and retention of the draft at a 360px viewport.
