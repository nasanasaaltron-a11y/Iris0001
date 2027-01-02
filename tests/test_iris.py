import http.client
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import threading
import unittest
from unittest.mock import patch

from backend import assistant
from backend.server import make_server
from backend.review import inspect_source
from backend.storage import initialize
from backend.workspace import run


class Checks(unittest.TestCase):
    def test_parking_example(self):
        code = "def free(total, used, history=[]):\n    try:\n        return total - used or None\n    except:\n        return None"
        self.assertEqual([(item["line"], item["rule"]) for item in inspect_source(code)],
                         [(1, "PY101"), (3, "PY103"), (4, "PY102")])

    def test_return_outside_function(self):
        result = inspect_source("return 1")
        self.assertEqual([(f["line"], f["rule"]) for f in result], [(1, "PY108")])
        self.assertEqual(inspect_source("def f():\n    class C:\n        return 1")[0]["line"], 3)
        self.assertEqual(inspect_source("def value():\n    return 1"), [])
        self.assertEqual(inspect_source("if True:\n    return 1")[0]["line"], 2)

    def test_clean_and_syntax_error(self):
        self.assertEqual(inspect_source("def free(total, used):\n    return total - used"), [])
        self.assertEqual(inspect_source("if x\n    pass")[0]["rule"], "PY001")

    def test_more_diagnostics(self):
        cases = {"PY104": "d = {'x': 1, 'x': 2}", "PY105": "x is 1000",
                 "PY106": "assert (x > 0, 'bad')", "PY107": "1 / 0"}
        for expected, source in cases.items():
            with self.subTest(source=source):
                self.assertEqual(inspect_source(source)[0]["rule"], expected)

    def test_no_execution(self):
        with TemporaryDirectory() as root:
            path = Path(root) / "unexpected"
            inspect_source(f"open({str(path)!r}, 'w').close()")
            self.assertFalse(path.exists())

    def test_bound_input(self):
        for bad in ("", " \n", "\0", "x" * 50001, None):
            with self.assertRaises(ValueError):
                inspect_source(bad)


class Workspace(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "test.db"
        initialize(self.path)

    def do(self, action, project=1, **data):
        return run(self.path, {"action": action, "project": project, **data})

    def review(self):
        return self.do("review", source="items = {1: 0, 1: 3}", name="demo.py")["id"]

    def test_preview_is_not_saved(self):
        self.do("preview", source="x = 2", name="hello.py")
        self.assertEqual(self.do("state")["reviews"], [])

    def test_saved_feedback_and_task(self):
        rid = self.review()
        self.do("feedback", id=rid, note="Keep both values")
        task = self.do("task", review=rid, title="Rename key")
        self.assertEqual(task, self.do("task", review=rid, title="Rename key"))
        self.do("status", id=task["id"], done=True)
        initialize(self.path)
        result = self.do("open", id=rid)
        self.assertEqual(result["feedback"], "Keep both values")
        self.assertEqual(result["findings"][0]["rule"], "PY104")
        self.assertEqual(self.do("state")["tasks"][0]["done"], 1)

    def test_project_isolation(self):
        other = self.do("newProject", name="Second")["id"]
        rid = self.review()
        tid = self.do("task", title="Test")["id"]
        self.assertEqual(self.do("state", other)["reviews"], [])
        for action, data in (("open", dict(id=rid)), ("feedback", dict(id=rid, note="other")),
                             ("task", dict(title="Other", review=rid)), ("status", dict(id=tid, done=True))):
            with self.subTest(action=action), self.assertRaises(ValueError):
                self.do(action, other, **data)

    def test_validate_input(self):
        for invalid in (True, -1, 0, 2**70, "1", 1.0):
            with self.assertRaises(ValueError):
                self.do("state", project=invalid)
        with self.assertRaises(ValueError):
            self.do("newProject", name="  my WORKSPACE ")
        with self.assertRaises(ValueError):
            self.do("status", id=1, done="false")

    def test_truncated_findings_disclosed(self):
        result = self.do("review", source="1/0\n" * 100, name="demo.py")
        self.assertEqual(result["total"], 100)
        self.assertEqual(len(result["findings"]), 75)

    @patch("backend.assistant.request")
    def test_local_model_interface(self, fake):
        fake.side_effect = [{"models": [{"name": "tiny", "size": 200}]}, {},
                            {"done": True, "done_reason": "stop", "message": {"content": "Try a guard."}}]
        self.do("ask", model="tiny", mode="Review", message="Explain this snippet")
        self.assertEqual(self.do("state")["chat"][0]["answer"], "Try a guard.")
        self.assertEqual(fake.call_args.args[0], "/api/chat")
        self.assertFalse(fake.call_args.args[1]["stream"])

    @patch("backend.assistant.request")
    def test_cloud_and_unavailable_models(self, fake):
        fake.return_value = {"models": [{"name": "remote:cloud", "size": 100},
                                        {"name": "remote", "size": 1, "remote_host": "example"},
                                        {"name": "local", "size": 4}]}
        self.assertEqual(self.do("models")["models"], ["local"])
        with self.assertRaises(assistant.ModelError):
            self.do("ask", model="missing", mode="Draft", message="Write")
        self.assertFalse(self.do("state")["chat"])
        fake.side_effect = assistant.ModelError("Offline")
        self.assertEqual(self.do("models")["error"], "Offline")
        self.assertIsInstance(self.review(), int)

    @patch("backend.assistant.reply", return_value="Result")
    def test_chat_context_respects_projects_and_modes(self, reply):
        other = self.do("newProject", name="Other")["id"]
        for project, mode in [(1,"Review"), (1,"Decision"), (other,"Review"), (1,"Review")]:
            self.do("ask", project, model="test", mode=mode, message="Question")
        self.assertEqual([len(call.args[2]) for call in reply.call_args_list], [0, 0, 0, 1])
        self.assertEqual(len(self.do("state", other)["chat"]), 1)


class Server(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "server.db"
        self.start()
        self.addCleanup(self.stop)

    def start(self):
        self.server = make_server(self.path)
        self.thread = threading.Thread(target=self.server.serve_forever, args=(0.02,), daemon=True)
        self.thread.start()

    def stop(self):
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()

    def query(self, path="/api", data=None, headers=None, expect=200):
        client = http.client.HTTPConnection(*self.server.server_address, timeout=4)
        try:
            payload = json.dumps(data).encode() if data is not None else None
            fields = {"Content-Type": "application/json", "X-IRIS": "local", **(headers or {})}
            client.request("POST" if payload is not None else "GET", path, payload, fields)
            reply = client.getresponse()
            body = reply.read()
            self.assertEqual(reply.status, expect, body[:300])
            return json.loads(body) if "application/json" in reply.getheader("Content-Type") else body
        finally:
            client.close()

    def test_readiness(self):
        self.assertEqual(self.query("/api/health"), {"status": "ok", "database": True, "frontend": True})
        with patch("backend.server.ready", return_value=False):
            self.assertFalse(self.query("/api/health", expect=503)["database"])

    def test_assets_and_private_files(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        for path in ["/", "/app.css", "/app.js", "/iris.svg"]:
            self.assertTrue(self.query(path))
        for path in ["/iris.db", "/../workspace.py", "/.git/config"]:
            self.query(path, expect=404)

    def test_local_request_boundary(self):
        for key, value in [("Host", "external.invalid"), ("Origin", "https://external.invalid"),
                           ("X-IRIS", ""), ("Sec-Fetch-Site", "cross-site")]:
            self.query(data={"action": "state", "project": 1}, headers={key:value}, expect=403)
        self.query(data={}, headers={"Content-Type": "text/plain"}, expect=415)
        self.query(data=[], expect=400)
        self.query(data={"action": "bad", "project": 1}, expect=400)

    def test_full_restart(self):
        req = {"project": 1, "action": "review", "name": "sample.py", "source": "2 / 0"}
        row = self.query(data=req)
        self.query(data={"project":1, "action":"feedback", "id":row["id"], "note":"Handle zero"})
        self.stop()
        self.start()
        saved = self.query(data={"project":1, "action":"open", "id":row["id"]})
        self.assertEqual(saved["feedback"], "Handle zero")
        self.assertEqual(saved["source"], req["source"])
        self.assertEqual(saved["findings"][0]["line"], 1)


if __name__ == "__main__":
    unittest.main()
