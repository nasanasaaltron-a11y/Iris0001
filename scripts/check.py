"""Cloud or local preflight. Only temporary data and loopback requests."""
import http.client
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
from contextlib import closing

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.server import make_server


def check(value, message):
    if not value:
        raise RuntimeError(message)


def exercise(path, *, reopen):
    with make_server(path) as server:
        worker = threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True)
        worker.start()

        def request(url, **fields):
            with closing(http.client.HTTPConnection(*server.server_address, timeout=5)) as conn:
                data = json.dumps({"project": 1, **fields}) if fields else None
                conn.request("POST" if data else "GET", url, data,
                             headers={"Content-Type": "application/json", "X-IRIS": "local"})
                response = conn.getresponse()
                raw = response.read()
                check(response.status == 200, f"{url} returned {response.status}")
                return json.loads(raw) if "json" in response.getheader("Content-Type") else raw

        try:
            check(request("/api/health") == {"status": "ok", "database": True, "frontend": True},
                  "Readiness probe failed")
            if reopen:
                record = request("/api", action="open", id=1)
                check(record["feedback"] == "Handle zero", "Feedback missing after restart")
                check(request("/api", action="state")["tasks"][0]["review"] == 1, "Task link lost")
                return
            check(b"/app.js" in request("/"), "Missing application entry point")
            for asset in ["/app.js", "/app.css", "/iris.svg"]:
                check(request(asset), f"Empty {asset}")
            row = request("/api", action="review", name="example.py", source="result = 2 / 0")
            check(row["findings"][0]["rule"] == "PY107", "Unexpected rule output")
            request("/api", action="feedback", id=row["id"], note="Handle zero")
            request("/api", action="task", title="Check zero", review=row["id"])
            pid = request("/api", action="newProject", name="Separate")["id"]
            check(not request("/api", action="state", project=pid)["reviews"], "Cross-project data")
        finally:
            server.shutdown()
            worker.join(timeout=5)


def main():
    subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                   cwd=ROOT, check=True)
    node = shutil.which("node")
    if node:
        subprocess.run([node, "--check", "frontend/app.js"], cwd=ROOT, check=True)
        print("PASS JavaScript syntax")
    else:
        print("SKIP JavaScript syntax (Node unavailable)")
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "test.db"
        exercise(db, reopen=False)
        copy = Path(tmp) / "restored.db"
        shutil.copyfile(db, copy)
        exercise(copy, reopen=True)
        with closing(sqlite3.connect(copy)) as conn:
            check(conn.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "SQLite integrity")
            check(not conn.execute("PRAGMA foreign_key_check").fetchall(), "SQLite relationships")
    print("PASS loopback HTTP, static files, review, task, feedback, isolation, restart and restore")
    print("Separate checks required for browser interaction, Windows launcher and real Ollama.")


if __name__ == "__main__":
    main()
