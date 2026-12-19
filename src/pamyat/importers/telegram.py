"""Telegram Desktop JSON export parser."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator

from ..models import Message
from .base import BaseImporter, read_text_auto


def _extract_text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        parts: list[str] = []
        for segment in value:
            if isinstance(segment, str):
                parts.append(segment)
            elif isinstance(segment, dict):
                text = segment.get("text")
                if isinstance(text, str):
                    parts.append(text)
        return "".join(parts)
    return ""


def _parse_timestamp(item: dict[str, Any]) -> datetime | None:
    raw = item.get("date")
    if isinstance(raw, str) and raw:
        try:
            return datetime.fromisoformat(raw.replace("Z", "+00:00")).replace(tzinfo=None)
        except ValueError:
            pass
    unix = item.get("date_unixtime")
    if unix is not None:
        try:
            return datetime.fromtimestamp(int(unix))
        except (ValueError, TypeError, OSError):
            return None
    return None


class TelegramImporter(BaseImporter):
    platform = "telegram"

    def parse(self, path: Path, chat_id: str | None = None) -> Iterator[Message]:
        data = json.loads(read_text_auto(path))
        if isinstance(data, dict):
            default_chat = str(data.get("name") or Path(path).stem)
            items = data.get("messages", [])
        elif isinstance(data, list):
            default_chat = Path(path).stem
            items = data
        else:
            return
        chat = chat_id or default_chat

        for item in items:
            if not isinstance(item, dict):
                continue
            message_type = item.get("type")
            if message_type not in (None, "message"):
                continue
            sender = item.get("from") or item.get("from_id")
            if not sender:
                continue
            text = _extract_text(item.get("text")).strip()
            if not text:
                continue
            timestamp = _parse_timestamp(item)
            if timestamp is None:
                continue
            yield Message(
                platform=self.platform,
                chat_id=chat,
                sender=str(sender),
                timestamp=timestamp,
                text=text,
                source_file=str(path),
            )
