"""DiscordChatExporter JSON export parser."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator

from ..models import Message
from .base import BaseImporter, read_text_auto

_ALLOWED_TYPES = ("Default", "Reply")


def _parse_timestamp(item: dict[str, Any]) -> datetime | None:
    raw = item.get("timestamp")
    if isinstance(raw, str) and raw:
        try:
            return datetime.fromisoformat(raw.replace("Z", "+00:00")).replace(tzinfo=None)
        except ValueError:
            return None
    return None


class DiscordImporter(BaseImporter):
    platform = "discord"

    def parse(self, path: Path, chat_id: str | None = None) -> Iterator[Message]:
        data = json.loads(read_text_auto(path))
        if not isinstance(data, dict):
            return
        channel = data.get("channel")
        default_chat = (
            str(channel.get("name") or Path(path).stem)
            if isinstance(channel, dict)
            else Path(path).stem
        )
        items = data.get("messages", [])
        if not isinstance(items, list):
            return
        chat = chat_id or default_chat

        for item in items:
            if not isinstance(item, dict):
                continue
            if item.get("type") not in _ALLOWED_TYPES:
                continue
            author = item.get("author")
            if not isinstance(author, dict):
                continue
            nickname = author.get("nickname")
            has_nick = isinstance(nickname, str) and nickname.strip()
            sender = nickname if has_nick else author.get("name")
            if not isinstance(sender, str) or not sender.strip():
                continue
            content = item.get("content")
            if not isinstance(content, str):
                continue
            text = content.strip()
            if not text:
                continue
            timestamp = _parse_timestamp(item)
            if timestamp is None:
                continue
            yield Message(
                platform=self.platform,
                chat_id=chat,
                sender=sender.strip(),
                timestamp=timestamp,
                text=text,
                source_file=str(path),
            )
