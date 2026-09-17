"""Token inspection, text chunking, and semantic/lexical search utilities."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Sequence

import numpy as np


def token_report(text: str, encoding_name: str = "cl100k_base") -> dict[str, object]:
    """Return token counts plus each token ID and decoded byte piece.

    Replacement characters are used when a token's bytes are not standalone UTF-8;
    individual tokens do not always correspond to complete characters.
    """
    import tiktoken

    encoding = tiktoken.get_encoding(encoding_name)
    token_ids = encoding.encode(text)
    pieces = [
        encoding.decode_single_token_bytes(item).decode("utf-8", errors="replace")
        for item in token_ids
    ]
    return {
        "characters": len(text),
        "token_count": len(token_ids),
        "characters_per_token": round(len(text) / len(token_ids), 2) if token_ids else 0.0,
        "tokens": [
            {"id": token_id, "piece": piece}
            for token_id, piece in zip(token_ids, pieces, strict=True)
        ],
    }


def chunk_words(text: str, size: int = 120, overlap: int = 20) -> list[str]:
    """Split whitespace-delimited words into overlapping fixed-size windows.

    Raises:
        ValueError: If size is non-positive or overlap is outside ``[0, size)``.
    """
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("Use size > 0 and 0 <= overlap < size.")
    words = text.split()
    step = size - overlap
    return [
        " ".join(words[start : start + size])
        for start in range(0, len(words), step)
        if words[start : start + size]
    ]


def cosine_similarity(left: np.ndarray, right: np.ndarray) -> float:
    """Return cosine similarity, or zero if either vector has zero magnitude."""
    denominator = float(np.linalg.norm(left) * np.linalg.norm(right))
    return float(np.dot(left, right) / denominator) if denominator else 0.0


@dataclass(frozen=True, slots=True)
class SearchHit:
    """One ranked corpus item and its similarity score."""

    index: int
    text: str
    score: float


class SemanticIndex:
    """Small in-memory embedding index backed by Sentence Transformers."""

    def __init__(self, texts: Sequence[str], model_name: str = "all-MiniLM-L6-v2") -> None:
        """Embed a non-empty corpus using ``model_name``."""
        if not texts:
            raise ValueError("At least one corpus item is required.")
        from sentence_transformers import SentenceTransformer

        self.texts = list(texts)
        self.model = SentenceTransformer(model_name)
        self.vectors = np.asarray(self.model.encode(self.texts), dtype=float)

    def search(self, query: str, top_k: int = 5) -> list[SearchHit]:
        """Return up to ``top_k`` items in descending similarity order."""
        query_vector = np.asarray(self.model.encode([query])[0], dtype=float)
        ranked = sorted(
            (
                SearchHit(i, text, cosine_similarity(query_vector, vector))
                for i, (text, vector) in enumerate(zip(self.texts, self.vectors, strict=True))
            ),
            key=lambda hit: hit.score,
            reverse=True,
        )
        return ranked[: max(1, top_k)]


def lexical_similarity(query: str, document: str) -> float:
    """Return lowercase alphanumeric Jaccard similarity for two strings."""
    words = lambda value: set(re.findall(r"[a-z0-9]+", value.lower()))
    query_words, document_words = words(query), words(document)
    union = query_words | document_words
    return len(query_words & document_words) / len(union) if union else 0.0
