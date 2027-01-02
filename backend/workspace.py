"""Project-scoped persistence. The database belongs to the current OS user."""
from contextlib import closing
import json
import sqlite3
import threading

from . import assistant, agents, local_model
from .changes import inspect_files
from .review import check_text, inspect_source, MAX_SOURCE, MAX_FINDINGS

MODEL_SLOT = threading.Lock()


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
            # Serialize the lookup and insert for a linked finding. The
            # default deferred transaction begins too late to prevent races.
            if request.get("action") == "task" and request.get("review") is not None:
                db.execute("BEGIN IMMEDIATE")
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
    if action == "specialists":
        return {"specialists": agents.catalog()}
    if action == "suggestSpecialist":
        message = check_text(req.get("message"), "message", 5000)
        return {"trained": local_model.predict(message), "keywords": agents.route(message)}
    if action == "previewChanges":
        return inspect_files(req.get("files"))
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
        specialist = req.get("specialist")
        if specialist is not None:
            agents.specialist_instruction(specialist)
            profile = next((p for p in agents.catalog() if p["id"] == specialist), None)
            if not profile:
                raise ValueError("Select a valid specialist.")
            mode = profile["mode"]
        history_mode = "agent:" + specialist if specialist else mode
        if not MODEL_SLOT.acquire(blocking=False):
            raise ValueError("A local model is busy. Retry when it finishes.")
        try:
            history = rows("SELECT question,answer FROM exchange WHERE project=? AND mode=? ORDER BY id DESC LIMIT 2",
                           (pid, history_mode))[::-1]
            if specialist:
                answer = assistant.reply(model, mode, history, message, specialist=specialist)
            else:
                answer = assistant.reply(model, mode, history, message)
            row = db.execute("INSERT INTO exchange(project,mode,model,question,answer) VALUES(?,?,?,?,?)",
                             (pid, history_mode, model, message, answer))
            return {"id": row.lastrowid}
        finally:
            MODEL_SLOT.release()
    raise ValueError("Unknown operation.")
