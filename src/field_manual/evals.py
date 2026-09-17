"""Versioned RAG evaluation cases, execution, grading, and summaries.

Retrieval, answer content, and citation correctness are recorded separately so a
single pass rate cannot hide where the system failed.  Keyword grading is a small,
deterministic baseline and is not presented as semantic judgment.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

from .config import DATA_DIR
from .gemini import GeminiGateway
from .rag import RagPipeline


@dataclass(frozen=True, slots=True)
class EvalCase:
    """One fixed question and its minimal expected evidence/content signals."""

    id: str
    category: str
    question: str
    expected_answer_keywords: list[str]
    expected_source_chunk_ids: list[str]


@dataclass(slots=True)
class EvalResult:
    """Measured outcome for one evaluation case and one pinned model."""

    id: str
    category: str
    retrieval_correct: bool
    answer_correct: bool
    citation_correct: bool
    latency_ms: float
    input_tokens: int
    output_tokens: int
    model_id: str
    answer: str

    @property
    def passed(self) -> bool:
        """Return whether retrieval, answer, and citation checks all passed."""
        return self.retrieval_correct and self.answer_correct and self.citation_correct


def load_cases(path: Path = DATA_DIR / "evals" / "cases_v1.jsonl") -> list[EvalCase]:
    """Parse non-empty lines from a versioned JSONL evaluation dataset."""
    return [EvalCase(**json.loads(line)) for line in path.read_text(encoding="utf-8").splitlines() if line]


def run_case(case: EvalCase, rag: RagPipeline, gateway: GeminiGateway, top_k: int = 3) -> EvalResult:
    """Run and deterministically grade one case against a RAG pipeline."""
    response = rag.answer(case.question, gateway, top_k)
    text = response.answer.casefold()
    ids = [chunk.id for chunk in response.chunks]
    return EvalResult(
        id=case.id,
        category=case.category,
        retrieval_correct=bool(set(ids) & set(case.expected_source_chunk_ids)),
        answer_correct=all(keyword.casefold() in text for keyword in case.expected_answer_keywords),
        citation_correct=any(f"[{chunk_id}]" in response.answer for chunk_id in case.expected_source_chunk_ids),
        latency_ms=response.generation.trace.latency_ms,
        input_tokens=response.generation.trace.input_tokens,
        output_tokens=response.generation.trace.output_tokens,
        model_id=gateway.model,
        answer=response.answer,
    )


def run_suite(cases: Iterable[EvalCase], rag: RagPipeline, gateway: GeminiGateway) -> list[EvalResult]:
    """Run cases sequentially, preserving their input order."""
    return [run_case(case, rag, gateway) for case in cases]


def summary(results: Iterable[EvalResult]) -> dict[str, float | int]:
    """Aggregate pass and component rates, returning zeroes for an empty input."""
    rows = list(results)
    total = len(rows)
    return {
        "cases": total,
        "pass_rate": sum(row.passed for row in rows) / total if total else 0.0,
        "retrieval_rate": sum(row.retrieval_correct for row in rows) / total if total else 0.0,
        "answer_rate": sum(row.answer_correct for row in rows) / total if total else 0.0,
        "citation_rate": sum(row.citation_correct for row in rows) / total if total else 0.0,
    }


def serialise(results: Iterable[EvalResult]) -> list[dict[str, object]]:
    """Convert results to JSON-ready dictionaries including the computed pass flag."""
    return [{**asdict(row), "passed": row.passed} for row in results]
