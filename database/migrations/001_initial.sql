-- Existing unversioned installations already contain these four tables.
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
