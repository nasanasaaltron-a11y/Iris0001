# Verification and acceptance plan

Run `python scripts/check.py` in the repository root. It runs the Python suite, checks JavaScript syntax when Node is installed and performs a loopback smoke test with synthetic records in temporary storage. No model download, token or external account is needed. Use `python -m unittest discover -s tests -k return_outside_function` for a focused example.

## User acceptance cases

| ID | Scenario and action | Expected observation |
| --- | --- | --- |
| T01 | On Windows extract to a path with spaces and launch Start-IRIS.cmd with a supported Python | One local URL is printed. The page opens and a restart finds the same data |
| T02 | Open parking example without saving, then save once | No preview record. One saved review with three findings on lines 1, 7 and 8 |
| T03 | Select line 7, add its task, save a note, restart and reopen History | Selection matches the source. Task and note survive. Linked task creation is repeatable |
| T04 | Repeat T02–T03 at desktop and 360px width, then by keyboard | Controls remain reachable, dialogs return focus and the page does not scroll sideways |
| T05 | Use two projects. Delay or fail B while switching from A | No A content appears under B. Retry loads B correctly |
| T06 | Preview `return 1` and then a valid function with a return | First gets PY108 on line 1. Second has no PY108 |
| T07 | Use no Ollama, then an approved local model | Offline review remains usable. Real model gives a response scoped to the correct project and mode |
| T08 | Upgrade a copy of the unversioned database twice and restart | Existing links and notes survive and schema version is 1 |
| T09 | Rehearse rollback in an isolated data directory | Prior version opens its matching backup without changing the original |
| T10 | Decline, change and expire proposed external actions | No side effect occurs. Reuse of an approval is rejected |
| T11 | Interrupt voice, deny microphone and stop a remote job | Capture ends, text works, job state reconciles correctly |

T10 and T11 depend on future integrations. The [evidence page](EVIDENCE.md) records completed checks separately.

## Review rules

| Rule | Finding |
| --- | --- |
| PY001 | Parser syntax error |
| PY101 | Mutable default argument |
| PY102 | Bare exception handler |
| PY103 | Falsy value potentially converted to None |
| PY104 | Duplicate literal dictionary key |
| PY105 | Literal identity comparison |
| PY106 | Nonempty tuple assertion |
| PY107 | Constant numeric division, floor division or remainder by zero |
| PY108 | Return outside function scope |

Add a positive case and a counterexample when introducing a rule. A clean static review does not prove correctness. For user bugs, capture the smallest synthetic reproducer and record the failing test before the fix and the passing output after it.

## Optional Chromium suite

Use a development Python environment with Playwright and an installed Chromium browser. Run `python scripts/browser_check.py` at the repository root. The runner starts a private loopback server on an unused port and uses a disposable database. `--only switch` injects a delayed and failed request. `--only parking` repeats the keyboard and restart flow at three viewport widths. No browser package is required to run IRIS or its standard preflight.
