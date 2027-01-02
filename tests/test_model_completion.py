import unittest
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory

from backend import assistant
from backend.storage import initialize
from backend.workspace import run


class CompletionTests(unittest.TestCase):
    def invoke(self, result):
        with patch("backend.assistant.request", side_effect=[
            {"models": [{"name": "local", "size": 100}]}, {}, result
        ]):
            return assistant.reply("local", "General", [], "Hello")

    def test_completed_reply(self):
        self.assertEqual(self.invoke({"done": True, "done_reason": "stop",
                                      "message": {"content": "Hello!"}}), "Hello!")

    def test_incomplete_or_unconfirmed_reply_is_not_saved_as_complete(self):
        for result in (
            {"done": True, "done_reason": "length", "message": {"content": "Partial"}},
            {"done": False, "message": {"content": "Partial"}},
            {"message": {"content": "Partial"}},
            {"done": True, "done_reason": "unknown", "message": {"content": "Partial"}},
        ):
            with self.subTest(result=result), self.assertRaisesRegex(assistant.ModelError, "incomplete"):
                self.invoke(result)

    def test_empty_response_is_rejected(self):
        with self.assertRaises(assistant.ModelError):
            self.invoke({"done": True, "done_reason": "stop", "message": {"content": ""}})

    def test_partial_response_does_not_enter_project_history(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.db"
            initialize(path)
            with patch("backend.assistant.request", side_effect=[
                {"models": [{"name": "local", "size": 100}]}, {},
                {"done": True, "done_reason": "length", "message": {"content": "Partial"}},
            ]):
                with self.assertRaises(assistant.ModelError):
                    run(path, {"action": "ask", "project": 1, "model": "local",
                               "mode": "General", "message": "Hello"})
            self.assertEqual(run(path, {"action": "state", "project": 1})["chat"], [])
