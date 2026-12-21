"""Signal Desktop text export parser."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Iterator

from ..models import Message
from ..textnorm import clean_invisible
from .base import BaseImporter, read_text_auto

SIGNAL_LINE_RE = re.compile(
    r"^\[(?P<dt>\d{4}-\d{2}-\d{2},\s*\d{2}:\d{2}:\d{2})\]\s+(?P<rest>.*)$"
)


def _parse_timestamp(raw: str) -> datetime | None:
    normalized = re.sub(r"\s+", " ", raw).strip()
    try:
        return datetime.strptime(normalized, "%Y-%m-%d, %H:%M:%S")
    except ValueError:
        return None


def _split_sender(body: str) -> tuple[str | None, str]:
    if ": " not in body:
        return None, ""
    sender, text = body.split(": ", 1)
    sender = sender.strip()
    if not sender:
        return None, ""
    return sender, text.strip()


class SignalImporter(BaseImporter):
    platform = "signal"

    def parse(self, path: Path, chat_id: str | None = None) -> Iterator[Message]:
        raw = read_text_auto(path)
        chat = chat_id or Path(path).stem
        current: Message | None = None

        for raw_line in raw.splitlines():
            line = clean_invisible(raw_line).rstrip()
            if not line.strip():
                continue
            match = SIGNAL_LINE_RE.match(line.strip())
            if match is None:
                if current is not None:
                    current.text = f"{current.text}\n{line.strip()}".strip()
                continue
            timestamp = _parse_timestamp(match.group("dt"))
            if timestamp is None:
                continue
            sender, text = _split_sender(match.group("rest"))
            if sender is None:
                if current is not None and current.text:
                    yield current
                current = None
                continue
            if current is not None and current.text:
                yield current
            current = Message(
                platform=self.platform,
                chat_id=chat,
                sender=sender,
                timestamp=timestamp,
                text=text,
                source_file=str(path),
            )

        if current is not None and current.text:
            yield current
