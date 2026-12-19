"""WhatsApp exported chat (.txt) parser.

Supports the common Android and iOS export formats, including Arabic
date/time markers (ص / م), 12/24-hour clocks, and multi-line messages.
Day-first dates (dd/mm/yyyy) are the default; month-first dates are also
parsed when the first number is not a valid day.
"""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Iterator

from ..models import Message
from ..textnorm import clean_invisible
from .base import BaseImporter, read_text_auto

_DATE_FORMATS = (
    "%d/%m/%Y, %I:%M %p",
    "%m/%d/%Y, %I:%M %p",
    "%d/%m/%Y, %I:%M:%S %p",
    "%m/%d/%Y, %I:%M:%S %p",
    "%d/%m/%Y, %H:%M",
    "%m/%d/%Y, %H:%M",
    "%d/%m/%Y, %H:%M:%S",
    "%Y-%m-%d, %I:%M %p",
    "%Y-%m-%d, %H:%M",
    "%Y-%m-%d, %H:%M:%S",
    "%Y/%m/%d, %H:%M",
    "%d.%m.%Y, %H:%M",
    "%d-%m-%Y, %H:%M",
    "%d/%m/%y, %I:%M %p",
    "%d/%m/%y, %H:%M",
    "%m/%d/%y, %I:%M %p",
    "%m/%d/%y, %H:%M",
)

_DATETIME_LINE_RE = re.compile(r"^(?P<dt>.+?)\s+[-–]\s+(?P<rest>.*)$")


def _normalize_datetime_text(raw: str) -> str:
    text = clean_invisible(raw)
    text = text.replace("\u202f", " ").replace("\u00a0", " ").replace("،", ",")
    text = re.sub(r"\s+", " ", text).strip()
    # Arabic time markers at the end of the string.
    text = re.sub(
        r"\s*([صم])\s*$",
        lambda match: " AM" if match.group(1) == "ص" else " PM",
        text,
    )
    # Latin am/pm, with optional dots.
    text = re.sub(
        r"\s*([AaPp])\.?[Mm]\.?\s*$",
        lambda match: " " + match.group(1).upper() + "M",
        text,
    )
    return re.sub(r"\s+", " ", text).strip()


def parse_datetime(raw: str) -> datetime | None:
    """Parse a WhatsApp date/time string. Return None when it is not one."""
    text = _normalize_datetime_text(raw)
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    return None


def _split_datetime_line(line: str) -> tuple[datetime | None, str]:
    stripped = line.strip()
    if stripped.startswith("["):
        end = stripped.find("] ")
        if end != -1:
            parsed = parse_datetime(stripped[1:end])
            if parsed is not None:
                return parsed, stripped[end + 2 :].strip()
            return None, ""
    match = _DATETIME_LINE_RE.match(stripped)
    if match:
        parsed = parse_datetime(match.group("dt"))
        if parsed is not None:
            return parsed, match.group("rest").strip()
    return None, ""


def _split_sender(body: str) -> tuple[str | None, str]:
    for separator in (": ", "：", ":"):
        if separator in body:
            sender, text = body.split(separator, 1)
            sender = sender.strip()
            if sender:
                return sender, text.strip()
    return None, ""


class WhatsAppImporter(BaseImporter):
    platform = "whatsapp"

    def parse(self, path: Path, chat_id: str | None = None) -> Iterator[Message]:
        raw = read_text_auto(path)
        chat = chat_id or Path(path).stem
        current: Message | None = None

        for raw_line in raw.splitlines():
            line = clean_invisible(raw_line).rstrip()
            if not line.strip():
                continue
            timestamp, body = _split_datetime_line(line)
            if timestamp is None:
                # A continuation of the previous message.
                if current is not None:
                    current.text = f"{current.text}\n{line.strip()}".strip()
                continue
            sender, text = _split_sender(body)
            if sender is None:
                # System line such as "Messages are end-to-end encrypted."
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
