"""Project-scoped persistence. The database belongs to the current OS user."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import threading

import assistant
from review import check_text, inspect_source, MAX_SOURCE, MAX_FINDINGS

MODEL_SLOT = threading.Lock()


def initialize(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS project (
          id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE COLLATE NOCASE);
        INSERT OR IGNORE INTO project (id, name) VALUES (1, 'My workspace');
        CREATE TABLE IF NOT EXISTS review (
          id INTEGER PRIMARY KEY, project INTEGER NOT NULL REFERENCES project,
          name TEXT NOT NULL, source TEXT NOT NULL, findings TEXT NOT NULL,
          total INTEGER NOT NULL, feedback TEXT NOT NULL DEFAULT '',
          created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS task (
          id INTEGER PRIMARY KEY, project INTEGER NOT NULL REFERENCES project,
          title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0,
          review INTEGER REFERENCES review);
        CREATE TABLE IF NOT EXISTS exchange (
          id INTEGER PRIMARY KEY, project INTEGER NOT NULL REFERENCES project,
          mode TEXT NOT NULL, model TEXT NOT NULL, question TEXT NOT NULL,
          answer TEXT NOT NULL, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE INDEX IF NOT EXISTS recent_reviews ON review(project, id);
        CREATE INDEX IF NOT EXISTS project_tasks ON task(project, done, id);
        CREATE INDEX IF NOT EXISTS recent_questions ON exchange(project, id);
        """)


def require_id(value):
    if type(value) is not int or not 0 < value < 2**63:
        raise ValueError("Select a valid item.")
    return value


def run(path, request):
    if not isinstance(request, dict):
        raise ValueError("Expected a JSON object.")
    with closing(sqlite3.connect(path, timeout=4)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        with db:
            return handle(db, request)


def handle(db, req):
    action = req.get("action")
    if action == "models":
        try:
            return {"models": assistant.installed(), "modes": list(assistant.MODES), "error": ""}
        except assistant.ModelError as exc:
            return {"models": [], "modes": list(assistant.MODES), "error": str(exc)}
    if action == "newProject":
        name = check_text(req.get("name"), "project name", 50)
        try:
            return {"id": db.execute("INSERT INTO project(name) VALUES (?)", (name,)).lastrowid}
        except sqlite3.IntegrityError as exc:
            raise ValueError("That project name already exists.") from exc

    pid = require_id(req.get("project"))
    if not db.execute("SELECT 1 FROM project WHERE id=?", (pid,)).fetchone():
        raise ValueError("Project not found.")

    def rows(sql, args=(pid,)):
        return [dict(row) for row in db.execute(sql, args)]

    def get_review(rid):
        row = db.execute("SELECT * FROM review WHERE project=? AND id=?", (pid, require_id(rid))).fetchone()
        if not row:
            raise ValueError("Review not found in this project.")
        return {**row, "findings": json.loads(row["findings"])}

    if action == "state":
        return {
            "projects": rows("SELECT * FROM project ORDER BY id", ()),
            "reviews": rows("SELECT id,name,created,total,feedback FROM review WHERE project=? ORDER BY id DESC"),
            "tasks": rows("SELECT * FROM task WHERE project=? ORDER BY done,id DESC"),
            "chat": rows("SELECT * FROM exchange WHERE project=? ORDER BY id DESC LIMIT 30")[::-1],
        }
    if action in ("review", "preview"):
        name = check_text(req.get("name"), "file name", 100)
        source = check_text(req.get("source"), "Python code", MAX_SOURCE, strip=False)
        findings = inspect_source(source)
        if action == "preview":
            return {"findings": findings[:MAX_FINDINGS], "total": len(findings)}
        rid = db.execute(
            "INSERT INTO review(project,name,source,findings,total) VALUES(?,?,?,?,?)",
            (pid, name, source, json.dumps(findings[:MAX_FINDINGS]), len(findings))).lastrowid
        return get_review(rid)
    if action == "open":
        return get_review(req.get("id"))
    if action == "feedback":
        rid = get_review(req.get("id"))["id"]
        note = check_text(req.get("note"), "feedback", 2000)
        db.execute("UPDATE review SET feedback=? WHERE id=? AND project=?", (note, rid, pid))
        return {"feedback": note}
    if action == "task":
        title = check_text(req.get("title"), "task", 200)
        rid = req.get("review")
        if rid is not None:
            get_review(rid)
            prior = db.execute("SELECT id FROM task WHERE project=? AND review=? AND title=?",
                               (pid, rid, title)).fetchone()
            if prior:
                return {"id": prior["id"]}
        return {"id": db.execute("INSERT INTO task(project,title,review) VALUES(?,?,?)",
                                 (pid, title, rid)).lastrowid}
    if action == "status":
        if type(req.get("done")) is not bool:
            raise ValueError("Invalid task status.")
        changed = db.execute("UPDATE task SET done=? WHERE project=? AND id=?",
                             (req["done"], pid, require_id(req.get("id"))))
        if not changed.rowcount:
            raise ValueError("Task not found in this project.")
        return {"done": req["done"]}
    if action == "ask":
        message = check_text(req.get("message"), "message", 5000)
        model = check_text(req.get("model"), "model", 200)
        mode = check_text(req.get("mode"), "mode", 50)
        if not MODEL_SLOT.acquire(blocking=False):
            raise ValueError("A local model is busy. Retry when it finishes.")
        try:
            history = rows("SELECT question,answer FROM exchange WHERE project=? AND mode=? ORDER BY id DESC LIMIT 2",
                           (pid, mode))[::-1]
            answer = assistant.reply(model, mode, history, message)
            row = db.execute("INSERT INTO exchange(project,mode,model,question,answer) VALUES(?,?,?,?,?)",
                             (pid, mode, model, message, answer))
            return {"id": row.lastrowid}
        finally:
            MODEL_SLOT.release()
    raise ValueError("Unknown operation.")
