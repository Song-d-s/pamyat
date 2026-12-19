"""Text cleaning shared by importers, FTS, and the fallback embedder."""

from __future__ import annotations

import re
import unicodedata

_INVISIBLE = dict.fromkeys(
    [
        0x200B,
        0x200C,
        0x200D,
        0x200E,
        0x200F,
        0x202A,
        0x202B,
        0x202C,
        0x202D,
        0x202E,
        0x2066,
        0x2067,
        0x2068,
        0x2069,
        0xFEFF,
    ]
)

# Tashkeel, Quranic marks, and tatweel.
_DIACRITICS_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
_TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)

_ALEF = str.maketrans(
    {
        "أ": "ا",
        "إ": "ا",
        "آ": "ا",
        "ٱ": "ا",
        "ى": "ي",
        "ئ": "ي",
        "ؤ": "و",
        "ة": "ه",
    }
)


def clean_invisible(text: str) -> str:
    """Remove bidi control characters and other invisible marks."""
    return text.translate(_INVISIBLE)


def normalize_arabic(text: str) -> str:
    """Normalize Arabic spelling variants and drop diacritics."""
    text = clean_invisible(text)
    text = unicodedata.normalize("NFKC", text)
    text = _DIACRITICS_RE.sub("", text)
    return text.translate(_ALEF).lower()


def normalize_for_search(text: str) -> str:
    """Normalize text and collapse whitespace for indexing."""
    return re.sub(r"\s+", " ", normalize_arabic(text)).strip()


def tokenize(text: str) -> list[str]:
    """Split normalized text into Unicode word tokens."""
    normalized = normalize_arabic(text)
    return [token for token in _TOKEN_RE.findall(normalized) if token]
