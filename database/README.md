# SQLite database

Start IRIS once to create the SQLite file. On Windows inspect `%LOCALAPPDATA%\IRIS\iris.db` or the terminal's printed path. For an isolated test, use `python iris.py --data-dir ./database/local --port 0` from the repository root. Keep database contents private.

- [Initial schema](migrations/001_initial.sql) defines four tables and three named indexes.
- [Initialization](../backend/storage.py) upgrades compatible unversioned data to version 1.
- [Data model and upgrade rules](../docs/DATA.md) describe constraints and recovery.
- [Storage tests](../tests/test_storage.py) exercise empty, legacy, incompatible and newer databases.

Do not check a live database, backup or SQLite journal into this public repository.
