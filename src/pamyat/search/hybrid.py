"""Reciprocal Rank Fusion for keyword + vector results."""

from __future__ import annotations


def rrf(
    fts_ids: list[int], vec_ids: list[int], k: int = 60
) -> list[tuple[int, float]]:
    """Merge two ranked id lists. Higher score means a better match."""
    scores: dict[int, float] = {}
    for rank, message_id in enumerate(fts_ids, start=1):
        scores[message_id] = scores.get(message_id, 0.0) + 1.0 / (k + rank)
    for rank, message_id in enumerate(vec_ids, start=1):
        scores[message_id] = scores.get(message_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda item: item[1], reverse=True)
