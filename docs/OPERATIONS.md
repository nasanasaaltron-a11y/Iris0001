# Operations and recovery

## Local run

1. Open the extracted repository root. Verify Python 3.10 or newer with `python --version`. On Windows use `py -3` in place of `python` if needed.
2. Run `python scripts/check.py`. Check any skipped items. The tests use isolated data.
3. Run `python iris.py` or start `Start-IRIS.cmd`. Copy the displayed address into a browser on that device. Stop with Ctrl+C.
4. For a separate test database, use `python iris.py --no-browser --port 0 --data-dir ./database/local`. This prints a free port. Keep this directory private.

## Troubleshooting

| Symptom | First check | Safe next action |
| --- | --- | --- |
| Port unavailable | Look at the terminal error | Use `--port 0` and the newly printed address |
| Page or stylesheet missing | Verify the entire frontend folder is present | Re-extract the full project into a fresh folder |
| 403 on local navigation | Compare the URL with the printed loopback URL | Open it directly. Keep host and origin checks enabled |
| No models | Check the local service and downloaded models | Refresh models. Keep working in review or tasks |
| Database cannot open | Confirm path, available storage and schema version | Keep original files. Inspect a copy with the matching software |
| Cloud browser cannot access the app | Verify the HTTP check in the same runtime | Record UI as unverified and use an approved browser-equipped workspace |
| GitHub push unavailable | Verify the account, branch and latest remote commit | Save a private patch. Never change the target branch to bypass permissions |

## Backup and restore rehearsal

Stop the application. Copy the data directory, including any SQLite companion files, to a new private location. Keep the original unchanged. Never commit the backup. Launch the matching build with `--data-dir` pointing at a separate copy of the backup. Reopen a known project, one review, its feedback and a linked task. Confirm the database health and row relationships. Stop the test instance. Record the version and observed result.

For rollback, open the prior code revision with its matching pre-upgrade backup in a fresh directory. Do not overwrite an active database or change its version by hand. If the backup is older than the latest edits, preserve both and report possible missing records before switching.
