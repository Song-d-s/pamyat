"""Full-text search with SQLite FTS5 (BM25 ranking)."""

from __future__ import annotations

import sqlite3

from ..textnorm import tokenize


def build_match_query(query: str) -> str | None:
    """Turn a natural query into a safe FTS5 OR query with quoted tokens."""
    tokens = tokenize(query)
    if not tokens:
        return None
    quoted: list[str] = []
    for token in tokens:
        if token in quoted:
            continue
        quoted.append('"' + token.replace('"', '""') + '"')
    return " OR ".join(quoted)


def search(
    conn: sqlite3.Connection,
    query: str,
    limit: int = 50,
    chat_id: str | None = None,
) -> list[int]:
    """Return matching message ids, best BM25 score first."""
    match = build_match_query(query)
    if match is None:
        return []
    fetch = limit if not chat_id else max(limit * 5, 200)
    try:
        rows = conn.execute(
            """
            SELECT rowid FROM messages_fts
            WHERE messages_fts MATCH ?
            ORDER BY bm25(messages_fts)
            LIMIT ?
            """,
            (match, fetch),
        ).fetchall()
    except sqlite3.OperationalError:
        return []
    ids = [row[0] for row in rows]
    if chat_id:
        placeholders = ",".join("?" for _ in ids)
        allowed = {
            row[0]
            for row in conn.execute(
                f"SELECT id FROM messages WHERE chat_id = ? AND id IN ({placeholders})",
                [chat_id, *ids],
            ).fetchall()
        }
        ids = [message_id for message_id in ids if message_id in allowed]
    return ids[:limit]
