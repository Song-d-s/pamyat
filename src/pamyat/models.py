"""Core data models."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class Message:
    platform: str
    chat_id: str
    sender: str
    timestamp: datetime
    text: str
    source_file: str | None = None

    def fingerprint(self) -> str:
        """Stable key used to skip duplicate imports."""
        raw = "\x1f".join(
            [
                self.platform,
                self.chat_id,
                self.sender,
                self.timestamp.isoformat(timespec="seconds"),
                self.text,
            ]
        )
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "platform": self.platform,
            "chat_id": self.chat_id,
            "sender": self.sender,
            "timestamp": self.timestamp.isoformat(timespec="seconds"),
            "text": self.text,
        }
        if self.source_file is not None:
            data["source_file"] = self.source_file
        return data
