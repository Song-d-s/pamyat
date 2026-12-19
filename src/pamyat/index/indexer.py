"""Import chats into SQLite and build the hybrid index."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from ..importers import iter_messages
from ..search import vector as vector_store
from ..storage import insert_message
from .embedder import Embedder


@dataclass(slots=True)
class ImportSummary:
    imported: int
    duplicates: int
    files: int = 1


def index_file(
    conn: sqlite3.Connection,
    path: Path | str,
    platform: str = "auto",
    chat_id: str | None = None,
) -> ImportSummary:
    """Import one exported chat and add FTS rows. Embeddings are added later."""
    path = Path(path)
    imported = 0
    duplicates = 0
    for message in iter_messages(path, platform=platform, chat_id=chat_id):
        message.source_file = str(path)
        if insert_message(conn, message):
            imported += 1
        else:
            duplicates += 1
    conn.commit()
    return ImportSummary(imported=imported, duplicates=duplicates)


def embed_pending(
    conn: sqlite3.Connection,
    embedder: Embedder,
    reset: bool = False,
    batch_size: int = 64,
) -> int:
    """Embed messages that have no vector yet. Return the number embedded."""
    vector_store.ensure_space(
        conn,
        embedder.dim,
        reset=reset,
        backend=embedder.name,
        model=getattr(embedder, "model_name", embedder.name),
    )
    rows = conn.execute(
        """
        SELECT m.id, m.sender, m.text
        FROM messages m
        LEFT JOIN message_vectors v ON v.message_id = m.id
        WHERE v.message_id IS NULL
        ORDER BY m.id
        """
    ).fetchall()
    total = 0
    for start in range(0, len(rows), batch_size):
        chunk = rows[start : start + batch_size]
        texts = [f"{row['sender']}: {row['text']}" for row in chunk]
        vectors = embedder.embed(texts)
        for row, vector in zip(chunk, vectors):
            vector_store.add(conn, row["id"], vector)
        conn.commit()
        total += len(chunk)
    return total
