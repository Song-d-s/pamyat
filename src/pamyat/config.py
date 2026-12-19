"""Configuration and environment handling.

Everything is local by default. The only allowed network endpoint is a
loopback address for Ollama.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

DEFAULT_DB = Path.home() / ".pamyat" / "pamyat.db"
DEFAULT_EMBED_MODEL = "intfloat/multilingual-e5-small"
DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_OLLAMA_MODEL = "granite3.2:8b"

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


def ensure_local_url(url: str) -> str:
    """Return a cleaned URL, or raise if it is not a loopback URL."""
    cleaned = url.strip().rstrip("/")
    parsed = urlparse(cleaned)
    if parsed.scheme not in {"http", "https"} or parsed.hostname not in LOCAL_HOSTS:
        raise ValueError(
            "Ollama URL must point to localhost. "
            "Память never sends chat data to a remote server."
        )
    return cleaned


@dataclass(frozen=True)
class Settings:
    db_path: Path = DEFAULT_DB
    embed_backend: str = "auto"  # auto | fastembed | hash
    embed_model: str = DEFAULT_EMBED_MODEL
    ollama_url: str = DEFAULT_OLLAMA_URL
    ollama_model: str = DEFAULT_OLLAMA_MODEL

    @classmethod
    def from_env(cls, db_path: Path | str | None = None) -> "Settings":
        resolved_db = db_path or os.environ.get("PAMYAT_DB") or DEFAULT_DB
        backend = os.environ.get("PAMYAT_EMBED_BACKEND", "auto").strip().lower()
        if backend not in {"auto", "fastembed", "hash"}:
            raise ValueError("PAMYAT_EMBED_BACKEND must be auto, fastembed, or hash")
        settings = cls(
            db_path=Path(resolved_db).expanduser(),
            embed_backend=backend,
            embed_model=os.environ.get("PAMYAT_EMBED_MODEL", DEFAULT_EMBED_MODEL),
            ollama_url=ensure_local_url(
                os.environ.get("PAMYAT_OLLAMA_URL", DEFAULT_OLLAMA_URL)
            ),
            ollama_model=os.environ.get("PAMYAT_OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL),
        )
        return settings
