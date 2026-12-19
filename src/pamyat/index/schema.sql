-- Память schema. One SQLite file holds messages, FTS5, and vectors.

CREATE TABLE IF NOT EXISTS meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS messages (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    platform     TEXT NOT NULL,
    chat_id      TEXT NOT NULL,
    sender       TEXT NOT NULL,
    timestamp    TEXT NOT NULL,
    text         TEXT NOT NULL,
    source_file  TEXT,
    fingerprint  TEXT NOT NULL UNIQUE,
    imported_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE INDEX IF NOT EXISTS idx_messages_chat ON messages (chat_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_messages_time ON messages (timestamp);

-- FTS5 gets normalized text so Arabic spelling variants match.
CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts USING fts5(
    text,
    sender,
    chat_id,
    tokenize = 'unicode61 remove_diacritics 2'
);

-- Canonical vector store. vec_messages (vec0) mirrors this when sqlite-vec is loaded.
CREATE TABLE IF NOT EXISTS message_vectors (
    message_id INTEGER PRIMARY KEY REFERENCES messages (id) ON DELETE CASCADE,
    dim        INTEGER NOT NULL,
    embedding  BLOB NOT NULL
);
