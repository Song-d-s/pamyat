"""Shared importer helpers."""

from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Iterator

from ..models import Message

_ENCODINGS = ("utf-8-sig", "utf-8", "cp1256", "cp1252", "latin-1")


class BaseImporter(ABC):
    platform: str

    @abstractmethod
    def parse(self, path: Path, chat_id: str | None = None) -> Iterator[Message]:
        """Yield messages from one exported file."""


def read_text_auto(path: Path | str) -> str:
    """Read an export with the first encoding that decodes it fully."""
    data = Path(path).read_bytes()
    for encoding in _ENCODINGS:
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def _detect_json_platform(path: Path) -> str:
    try:
        data = json.loads(read_text_auto(path))
    except (ValueError, OSError):
        return "telegram"
    if isinstance(data, dict) and isinstance(data.get("channel"), dict) and "messages" in data:
        return "discord"
    return "telegram"


_SIGNAL_HEADER_RE = re.compile(r"^\[\d{4}-\d{2}-\d{2},\s*\d{2}:\d{2}:\d{2}\]\s+")


def _detect_txt_platform(path: Path) -> str:
    try:
        text = read_text_auto(path)
    except OSError:
        return "whatsapp"
    for raw_line in text.splitlines()[:20]:
        line = raw_line.strip()
        if not line:
            continue
        if _SIGNAL_HEADER_RE.match(line):
            return "signal"
    return "whatsapp"


def detect_platform(path: Path | str) -> str:
    """Guess the platform from the file extension and content."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".json":
        return _detect_json_platform(path)
    if suffix == ".txt":
        return _detect_txt_platform(path)
    try:
        data = json.loads(read_text_auto(path))
    except (ValueError, OSError):
        return "whatsapp"
    if isinstance(data, dict) and isinstance(data.get("channel"), dict) and "messages" in data:
        return "discord"
    if isinstance(data, dict) and "messages" in data:
        return "telegram"
    if isinstance(data, list):
        return "telegram"
    return "whatsapp"
