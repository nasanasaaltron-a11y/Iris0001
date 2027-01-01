"""SQLite initialization for fresh installs and the original unversioned app."""
from contextlib import closing
from pathlib import Path
import sqlite3

SCHEMA_VERSION = 1
MIGRATION = Path(__file__).resolve().parents[1] / "database" / "migrations" / "001_initial.sql"
COLUMNS = {
    "project": "id,name",
    "review": "id,project,name,source,findings,total,feedback,created",
    "task": "id,project,title,done,review",
    "exchange": "id,project,mode,model,question,answer,created",
}


def validate(db):
    for table, columns in COLUMNS.items():
        # Only module constants are interpolated. No request data reaches SQL here.
        db.execute(f"SELECT {columns} FROM {table} LIMIT 0")


def initialize(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with closing(sqlite3.connect(path)) as db, db:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version == SCHEMA_VERSION:
                validate(db)
                return
            if version != 0:
                raise RuntimeError(f"Unsupported IRIS database version {version}. Preserve it and use the matching app.")
            existing = {r[0] for r in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
            if existing and existing != COLUMNS.keys():
                raise RuntimeError("Unexpected database layout. Use a separate IRIS data directory.")
            if existing:
                validate(db)
            script = MIGRATION.read_text(encoding="utf-8")
            db.executescript("BEGIN IMMEDIATE;\n" + script)
            validate(db)
            if db.execute("PRAGMA foreign_key_check").fetchone():
                raise RuntimeError("Database contains broken references. Check a backup before continuing.")
            db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
    except sqlite3.Error as exc:
        raise RuntimeError("Cannot initialize IRIS storage. Preserve the database and check the data directory.") from exc


def ready(path):
    """Do not recreate a missing file during a readiness check."""
    try:
        with closing(sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True, timeout=1)) as db:
            validate(db)
            return db.execute("PRAGMA user_version").fetchone()[0] == SCHEMA_VERSION
    except (OSError, sqlite3.Error):
        return False
