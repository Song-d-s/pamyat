"""Embedding backends.

``fastembed`` with multilingual-e5-small gives real semantic search.
When it is not installed, a deterministic hashing embedder keeps the whole
pipeline working offline. The fallback matches shared words and character
n-grams; it is not a replacement for a multilingual model.
"""

from __future__ import annotations

import hashlib
import importlib.util
import math
from typing import Protocol, Sequence

from ..config import Settings
from ..textnorm import tokenize

DIM = 384


class Embedder(Protocol):
    name: str
    dim: int

    def embed(self, texts: Sequence[str]) -> list[list[float]]: ...


class HashingEmbedder:
    """Deterministic feature-hashing embedder for words and character trigrams."""

    name = "hash"
    model_name = "hash"
    dim = DIM

    def _features(self, text: str) -> dict[str, float]:
        tokens = tokenize(text)
        features: dict[str, float] = {}
        for token in tokens:
            features[f"w:{token}"] = features.get(f"w:{token}", 0.0) + 1.0
            padded = f"<{token}>"
            if len(padded) >= 4:
                for i in range(len(padded) - 2):
                    gram = f"c:{padded[i : i + 3]}"
                    features[gram] = features.get(gram, 0.0) + 0.5
        for a, b in zip(tokens, tokens[1:]):
            bigram = f"b:{a} {b}"
            features[bigram] = features.get(bigram, 0.0) + 0.5
        return features

    def _embed_one(self, text: str) -> list[float]:
        vector = [0.0] * self.dim
        for feature, weight in self._features(text).items():
            digest = hashlib.blake2b(feature.encode("utf-8"), digest_size=8).digest()
            value = int.from_bytes(digest, "little")
            index = value % self.dim
            sign = 1.0 if (value >> 63) & 1 else -1.0
            vector[index] += sign * (1.0 + math.log(weight)) if weight >= 1.0 else sign * weight
        norm = math.sqrt(sum(x * x for x in vector))
        if norm > 0:
            vector = [x / norm for x in vector]
        return vector

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        return [self._embed_one(text) for text in texts]


class FastEmbedEmbedder:
    """Wrapper around fastembed.TextEmbedding."""

    name = "fastembed"

    def __init__(self, model_name: str) -> None:
        from fastembed import TextEmbedding

        self.model_name = model_name
        self._model = TextEmbedding(model_name=model_name)
        probe = next(iter(self._model.embed(["probe"])))
        self.dim = len(probe)

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        return [list(map(float, vector)) for vector in self._model.embed(list(texts))]


def fastembed_available() -> bool:
    return importlib.util.find_spec("fastembed") is not None


def make_embedder(settings: Settings) -> Embedder:
    """Pick an embedding backend from settings."""
    backend = settings.embed_backend
    if backend == "hash":
        return HashingEmbedder()
    if backend == "fastembed" or (backend == "auto" and fastembed_available()):
        try:
            return FastEmbedEmbedder(settings.embed_model)
        except ImportError as exc:
            raise RuntimeError(
                "fastembed is not installed. Install it with: pip install 'pamyat[semantic]'"
            ) from exc
    return HashingEmbedder()


def resolved_backend(settings: Settings) -> str:
    """Describe which backend would be used, without loading a model."""
    if settings.embed_backend == "hash":
        return "hash"
    if settings.embed_backend == "fastembed" or fastembed_available():
        return "fastembed"
    return "hash"
