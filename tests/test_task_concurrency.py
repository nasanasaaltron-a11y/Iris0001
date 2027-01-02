from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

from backend.storage import initialize
from backend.workspace import run


class TaskConcurrency(unittest.TestCase):
    def test_linked_task_requests_return_same_id(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.db"
            initialize(path)
            review = run(path, {"project": 1, "action": "review", "name": "x.py", "source": "1/0"})["id"]
            ready = Barrier(8)

            def create(_):
                ready.wait(timeout=10)
                return run(path, {"project": 1, "action": "task", "title": "Fix",
                                  "review": review})["id"]

            with ThreadPoolExecutor(max_workers=8) as pool:
                ids = list(pool.map(create, range(8)))
            self.assertEqual(len(set(ids)), 1)
            self.assertEqual(len(run(path, {"project": 1, "action": "state"})["tasks"]), 1)
