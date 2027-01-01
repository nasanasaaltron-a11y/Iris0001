# IRIS

**Local engineering assistant · Development build**

Review a Python snippet, see findings by line, turn one into a task, record feedback and reopen the result. These features use a local database and need no AI account. The optional assistant connects to an installed Ollama model. Voice, Gmail, remote execution and production hosting are pending.

[Codex Cloud prompt](docs/CODEX-CLOUD.md) · [Requirements](docs/REQUIREMENTS.md) · [Project status](PROJECT.md) · [All documents](docs/README.md) · [Hinglish walkthrough](docs/USER-GUIDE.md)

## Start the app

Use Python 3.10 or newer with SQLite support. Extract the whole project. On Windows double-click **Start-IRIS.cmd** or run `py -3 iris.py`. On Linux or macOS run `python3 iris.py`. Keep the terminal open. If needed, open [IRIS](http://127.0.0.1:8765/) on that same device. Stop with Ctrl+C.

**Try it** — Select **Review & save** on the parking example, choose **Line 7**, add a task, save feedback, then reopen the item in **History**. The example is a preview until saved. This is a limited static review. Never paste credentials or confidential material.

## Where everything lives

| Folder | What to inspect |
| --- | --- |
| [frontend/](frontend/) | Browser interface, editor, CSS, project and chat interactions |
| [backend/](backend/) | HTTP service, Python review rules, local AI adapter, SQLite access |
| [database/](database/) | [Versioned SQL](database/migrations/001_initial.sql) for projects, reviews, tasks and exchanges |
| [tests/](tests/) | Application, server, model contract and database tests |
| [scripts/](scripts/) | [One-command local and cloud check](scripts/check.py) |
| [docs/](docs/README.md) | Product, design, architecture, API, data, security, testing, operations and Codex handoff |
| [AGENTS.md](AGENTS.md) | Instructions for contributors and coding assistants |

The active SQLite file is created on first launch. On Windows it defaults to `%LOCALAPPDATA%\IRIS\iris.db`. On other systems it usually resides at `~/.iris/iris.db`. The terminal prints the actual path. Saved content is readable by the local OS account. Back it up before upgrades. The repository contains the schema and no user database.

## Run in a cloud development workspace

Select `nasanasaaltron-a11y/Iris0001` and `iris/development`. From the repository root, run the following commands. Use `python3` on systems where `python` is unavailable.

```sh
python scripts/check.py
python iris.py --no-browser --port 8765
```

The first command runs the regression suite, checks JavaScript syntax when Node is present and tests a temporary database through a loopback server. The second command starts the app until stopped. Inspect `GET /api/health` from the same workspace. This service has no public login. Keep it on loopback.

### Optional local AI

Select a downloaded model in **Model settings**. Read the [local AI guide](docs/AI.md) before downloading a model. Review code is sent to the local model only when you explicitly submit a prepared question. The current assistant cannot run a shell, send mail or deploy software.
