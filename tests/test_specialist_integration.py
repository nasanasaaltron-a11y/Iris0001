from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from backend.storage import initialize
from backend.workspace import run
from backend import assistant


class SpecialistIntegration(unittest.TestCase):
    def test_offline_catalog_and_suggestion(self):
        with TemporaryDirectory() as root:
            path = Path(root) / "test.db"
            initialize(path)
            catalog = run(path, {"action": "specialists", "project": 1})
            self.assertEqual(len(catalog["specialists"]), 14)
            suggestion = run(path, {"action": "suggestSpecialist", "project": 1,
                                    "message": "review this code diff"})
            self.assertEqual(suggestion["trained"]["category"], "review")
            self.assertEqual(suggestion["keywords"]["agent"], "review")
            self.assertEqual(run(path, {"action": "state", "project": 1})["chat"], [])
            with self.assertRaises(ValueError):
                run(path, {"action": "specialists", "project": 2})

    def test_selected_specialist_gets_instruction_and_own_history(self):
        with TemporaryDirectory() as root:
            path = Path(root) / "test.db"
            initialize(path)
            with patch("backend.assistant.reply", return_value="Guidance") as reply:
                for specialist in ("review", "testing", "review"):
                    run(path, {"action": "ask", "project": 1, "mode": "General",
                               "model": "local", "message": "Explain", "specialist": specialist})
                self.assertEqual([len(c.args[2]) for c in reply.call_args_list], [0, 0, 1])
                self.assertEqual(reply.call_args.kwargs["specialist"], "review")
                self.assertEqual(reply.call_args.args[1], "Review")
            with self.assertRaises(ValueError):
                run(path, {"action": "ask", "project": 1, "mode": "General",
                           "model": "local", "message": "Explain", "specialist": "invented"})

    def test_specialist_instruction_reaches_local_model(self):
        with patch("backend.assistant.request", side_effect=[
            {"models": [{"name": "local", "size": 1}]}, {},
            {"done": True, "done_reason": "stop", "message": {"content": "Advice"}}
        ]) as fake:
            self.assertEqual(assistant.reply("local", "General", [], "hello", specialist="review"), "Advice")
            system = fake.call_args.args[1]["messages"][0]["content"]
            self.assertIn("Code review", system)
            self.assertIn("cannot", system.lower())
