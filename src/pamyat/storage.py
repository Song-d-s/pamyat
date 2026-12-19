"""SQLite connection, schema, and shared queries."""

from __future__ import annotations

import sqlite3
from importlib import resources
from pathlib import Path

from .textnorm import normalize_for_search


def _schema_sql() -> str:
    return resources.files("pamyat.index").joinpath("schema.sql").read_text(encoding="utf-8")


def has_vec(conn: sqlite3.Connection) -> bool:
    """Return True when the sqlite-vec extension is loaded."""
    try:
        conn.execute("SELECT vec_version()").fetchone()
    except sqlite3.Error:
        return False
    return True


def connect(db_path: Path | str) -> sqlite3.Connection:
    """Open the database, try to load sqlite-vec, and apply the schema."""
    path = Path(db_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        import sqlite_vec

        conn.enable_load_extension(True)
        try:
            sqlite_vec.load(conn)
        finally:
            conn.enable_load_extension(False)
    except Exception:
        # The fallback vector store keeps the tool usable without sqlite-vec.
        pass
    conn.executescript(_schema_sql())
    return conn


def insert_message(conn: sqlite3.Connection, message) -> bool:
    """Insert one message and its FTS row. Return False for duplicates."""
    fingerprint = message.fingerprint()
    cur = conn.execute(
        """
        INSERT OR IGNORE INTO messages
            (platform, chat_id, sender, timestamp, text, source_file, fingerprint)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            message.platform,
            message.chat_id,
            message.sender,
            message.timestamp.isoformat(timespec="seconds"),
            message.text,
            message.source_file,
            fingerprint,
        ),
    )
    if cur.rowcount == 0:
        return False
    message_id = cur.lastrowid
    conn.execute(
        "INSERT INTO messages_fts(rowid, text, sender, chat_id) VALUES (?, ?, ?, ?)",
        (
            message_id,
            normalize_for_search(message.text),
            normalize_for_search(message.sender),
            normalize_for_search(message.chat_id),
        ),
    )
    return True


def fetch_messages(conn: sqlite3.Connection, ids: list[int]) -> dict[int, sqlite3.Row]:
    """Fetch messages by id. Return a mapping that keeps input order for callers."""
    if not ids:
        return {}
    placeholders = ",".join("?" for _ in ids)
    rows = conn.execute(
        f"SELECT * FROM messages WHERE id IN ({placeholders})", ids
    ).fetchall()
    return {row["id"]: row for row in rows}


def iter_messages(
    conn: sqlite3.Connection, chat_id: str | None = None
) -> list[sqlite3.Row]:
    """Return messages in chronological order, optionally for one chat."""
    if chat_id:
        return conn.execute(
            "SELECT * FROM messages WHERE chat_id = ? "
            "ORDER BY timestamp, id",
            (chat_id,),
        ).fetchall()
    return conn.execute("SELECT * FROM messages ORDER BY timestamp, id").fetchall()


def list_chats(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return conn.execute(
        """
        SELECT platform, chat_id, COUNT(*) AS messages,
               MIN(timestamp) AS first_at, MAX(timestamp) AS last_at
        FROM messages
        GROUP BY platform, chat_id
        ORDER BY messages DESC
        """
    ).fetchall()


def stats(conn: sqlite3.Connection) -> dict[str, int]:
    messages = conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    chats = conn.execute(
        "SELECT COUNT(*) FROM (SELECT DISTINCT platform, chat_id FROM messages)"
    ).fetchone()[0]
    embedded = conn.execute("SELECT COUNT(*) FROM message_vectors").fetchone()[0]
    return {"messages": messages, "chats": chats, "embedded": embedded}
