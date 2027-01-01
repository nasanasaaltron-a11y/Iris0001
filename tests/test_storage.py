from pathlib import Path
import sqlite3
import unittest
from contextlib import closing
from tempfile import TemporaryDirectory

from backend.storage import initialize, ready, SCHEMA_VERSION
from backend.workspace import run


class StorageTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "space file.db"

    def test_empty_then_ready(self):
        self.assertFalse(ready(self.db))
        self.assertFalse(self.db.exists())
        initialize(self.db)
        self.assertTrue(ready(self.db))

    def test_upgrade_preserves_reviews_tasks_and_feedback(self):
        initialize(self.db)
        run(self.db, dict(project=1, action="review", name="demo.py", source="return 1"))
        run(self.db, dict(project=1, action="feedback", id=1, note="Keep this note"))
        run(self.db, dict(project=1, action="task", title="Check syntax", review=1))
        with closing(sqlite3.connect(self.db)) as db:
            db.execute("PRAGMA user_version=0")
        initialize(self.db)
        initialize(self.db)
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], SCHEMA_VERSION)
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        state = run(self.db, dict(project=1, action="state"))
        self.assertEqual([x["feedback"] for x in state["reviews"]], ["Keep this note"])
        self.assertEqual([x["review"] for x in state["tasks"]], [1])

    def test_unknown_version_is_preserved(self):
        with closing(sqlite3.connect(self.db)) as db:
            db.execute("PRAGMA user_version=999")
        with self.assertRaisesRegex(RuntimeError, "Unsupported"):
            initialize(self.db)
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 999)

    def test_unrelated_database_is_preserved(self):
        with closing(sqlite3.connect(self.db)) as db:
            db.execute("CREATE TABLE unrelated(content TEXT)")
        with self.assertRaisesRegex(RuntimeError, "Unexpected"):
            initialize(self.db)
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT name FROM sqlite_master").fetchall(), [("unrelated",)])
