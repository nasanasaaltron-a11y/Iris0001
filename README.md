# IRIS • Local engineering assistant

An early single-user build for Python 3.10+. Runs on your computer using the Python standard library.

## Start

1. Extract the ZIP. On Windows double-click **Start-IRIS.cmd** or run `py -3 iris.py` in the extracted folder. On Linux or macOS run `python3 iris.py`.
2. Open http://127.0.0.1:8765/ if the browser does not open automatically. Keep the terminal running. Press Ctrl+C to stop. Use `--port 0` if the port is busy.
3. Select **Review & save** on the parking example. Open a finding's line, add a task and save feedback. Restart and open **History**. Use the workspace selector to keep projects separate.

## What works

- Python static review checks syntax, mutable defaults, bare exceptions, zero handling, duplicate keys, literal identity checks, tuple assertions and constant division by zero. Code is parsed without execution. This is a short list of heuristics, so verify each finding.
- Tasks, notes and code history persist in SQLite. The example is a preview until saved.
- Optional chat uses Ollama at 127.0.0.1 on port 11434. If installed, choose a downloaded local model under **Model settings**. For a first model, try `ollama pull qwen3.5:4b` if you have space and want the download. Refresh the list. The app never downloads a model itself. Without one the local review and tasks still work. Ask IRIS prepares a draft for review before submitting. The assistant has no shell, sending or deployment tools.

## Privacy and testing

Keep this app on loopback. Use only on a trusted single-user device. The database contains readable saved source, feedback and model conversations. Avoid secrets. The default location is `%LOCALAPPDATA%/IRIS/iris.db` on Windows or `~/.iris/iris.db` elsewhere. Override with `--data-dir PATH`. Back up that file with the server stopped.

Run `python -m unittest discover -s tests -v` from this folder. Model tests use doubles. The release checklist and unverified features are in [PROJECT.md](PROJECT.md).
