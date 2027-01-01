# Data model and migrations

[SQL migration 001](../database/migrations/001_initial.sql) and [storage.py](../backend/storage.py) are the implementation. The data directory is separate from the source checkout.

```mermaid
erDiagram
    PROJECT ||--o{ REVIEW : owns
    PROJECT ||--o{ TASK : owns
    PROJECT ||--o{ EXCHANGE : owns
    REVIEW o|--o{ TASK : explains
```

| Table | Data | Behavior |
| --- | --- | --- |
| `project` | Integer ID, case-insensitive unique name using SQLite NOCASE | Project 1 is initialized on a fresh database |
| `review` | Project, filename, submitted source, JSON findings, total, feedback, creation time | One snapshot per save. Editing feedback replaces the note |
| `task` | Project, title, completion flag, optional review | Repeated sequential creation with the same review and title returns the existing task |
| `exchange` | Project, mode, model, question, answer, creation time | Only completed request records are inserted after the adapter returns text |

Project references use foreign keys. The application additionally verifies that a linked review belongs to the selected project. Review and chat times default to SQLite CURRENT_TIMESTAMP. The client treats them as UTC. This database is readable by the current OS user. Browser storage holds selected project and model identifiers.

## Schema version 1

On startup, a new database or a compatible unversioned database receives the initial SQL inside an explicit transaction. The app checks expected columns and foreign key integrity before recording `PRAGMA user_version = 1`. A recognized version is validated on open. An unrelated set of tables or unsupported version stops startup. Never force a downgrade by manually changing the version.

## Proposed upgrade procedure

1. Stop writes and verify a separate backup. Rehearse the upgrade on a copy.
2. Add a new numbered SQL file with an explicit transition in the migration runner. The current runner handles version 1 only. Preserve historical migrations.
3. Before commit, check foreign keys, row relationships, expected columns and preserved notes. Test fresh install, upgrade twice, failure partway through and a newer unknown version.
4. Reopen the copy, verify an existing review and task, and document which prior app can read the backup. See [recovery](OPERATIONS.md).

Keep future decisions, approved jobs and action logs scoped to the project. Add tables only alongside the corresponding behavior. Never store provider secrets, raw audio or copied mail by default.
