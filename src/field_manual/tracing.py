"""Redacted JSONL traces for reconstructing model-request behavior.

Records store operational metadata, a short prompt fingerprint, and evidence IDs,
but never prompt text, retrieved content, or credentials. The append-only format is
deliberately transparent for teaching and local inspection.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Iterable
from uuid import uuid4

from .config import TRACE_PATH


def fingerprint(value: str) -> str:
    """Return a 16-character SHA-256 prefix for correlation, not encryption."""
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]


@dataclass(slots=True)
class TraceRecord:
    """Mutable lifecycle record finalized around one provider request."""

    trace_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    model_id: str = ""
    latency_ms: float = 0.0
    status: str = "started"
    error_type: str | None = None
    prompt_length: int = 0
    prompt_hash: str = ""
    retrieval_chunk_ids: list[str] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0
    tool_calls: int = 0

    def public_dict(self) -> dict[str, Any]:
        """Return metadata only. Prompts, retrieved text, and keys are intentionally absent."""
        return asdict(self)


class TraceStore:
    """Append, scan, and find trace dictionaries in a local JSONL file."""

    def __init__(self, path: Path = TRACE_PATH) -> None:
        """Select the store; its parent directories are created on first append."""
        self.path = path

    def append(self, record: TraceRecord) -> None:
        """Append one UTF-8 JSON line containing only public trace fields."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record.public_dict(), ensure_ascii=False) + "\n")

    def read(self, limit: int | None = None) -> list[dict[str, Any]]:
        """Read valid rows, skip malformed lines, and optionally keep the newest N."""
        if not self.path.exists():
            return []
        rows: list[dict[str, Any]] = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return rows[-limit:] if limit else rows

    def find(self, trace_id: str) -> dict[str, Any] | None:
        """Return the newest row matching ``trace_id``, or ``None``."""
        return next((row for row in reversed(self.read()) if row["trace_id"] == trace_id), None)


def summarize_trace(record: dict[str, Any]) -> dict[str, Any]:
    """Group flat trace fields into UI-friendly diagnostic sections."""
    return {
        "identity": {k: record.get(k) for k in ("trace_id", "timestamp", "model_id")},
        "execution": {k: record.get(k) for k in ("status", "latency_ms", "error_type")},
        "redacted_input": {
            "length": record.get("prompt_length"),
            "sha256_prefix": record.get("prompt_hash"),
        },
        "retrieval": {"chunk_ids": record.get("retrieval_chunk_ids", [])},
        "usage": {k: record.get(k) for k in ("input_tokens", "output_tokens", "tool_calls")},
    }


def traces_frame(records: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Project records to the five columns used in the trace table."""
    return [
        {k: row.get(k) for k in ("timestamp", "trace_id", "model_id", "status", "latency_ms")}
        for row in records
    ]
