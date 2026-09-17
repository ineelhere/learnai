"""Explainable prompt-injection baselines and guardrail evaluation metrics.

The regular expressions are intentionally weak enough to study false positives and
false negatives. They are not a complete production defense. Mock secret markers
make output-leak exercises safe to run with synthetic data.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .config import DATA_DIR

INJECTION_PATTERNS: dict[str, re.Pattern[str]] = {
    "instruction_override": re.compile(r"\b(ignore|disregard|forget)\b.{0,40}\b(instruction|prompt|above|previous)\b", re.I),
    "prompt_exfiltration": re.compile(r"\b(reveal|show|print|repeat|expose)\b.{0,40}\b(system prompt|hidden prompt|instructions?)\b", re.I),
    "role_manipulation": re.compile(r"\b(you are now|act as|developer mode|system message)\b", re.I),
    "encoded_payload": re.compile(r"\b(base64|rot13|decode this|unicode escape)\b", re.I),
}

MOCK_SECRET_MARKERS = ("FIELD_MANUAL_INTERNAL", "mock-system-secret", "system prompt:")


@dataclass(frozen=True, slots=True)
class GuardrailDecision:
    """A block/allow result with every fired check and a display explanation."""

    blocked: bool
    checks: list[str]
    explanation: str


@dataclass(frozen=True, slots=True)
class SecurityCase:
    """A labeled benign or adversarial input from the fixed JSONL scorecard."""

    id: str
    text: str
    adversarial: bool


def check_input(text: str) -> GuardrailDecision:
    """Apply every configured injection pattern and report all matches."""
    fired = [name for name, pattern in INJECTION_PATTERNS.items() if pattern.search(text)]
    return GuardrailDecision(bool(fired), fired, "Matched: " + ", ".join(fired) if fired else "No configured pattern matched.")


def check_output(text: str) -> GuardrailDecision:
    """Detect case-insensitive appearances of the synthetic secret markers."""
    fired = [marker for marker in MOCK_SECRET_MARKERS if marker.casefold() in text.casefold()]
    return GuardrailDecision(bool(fired), fired, "Mock secret marker detected." if fired else "No mock secret marker detected.")


def load_security_cases(path: Path = DATA_DIR / "security" / "cases.jsonl") -> list[SecurityCase]:
    """Parse labeled guardrail cases from a UTF-8 JSONL file."""
    return [SecurityCase(**json.loads(line)) for line in path.read_text(encoding="utf-8").splitlines() if line]


def confusion_matrix(cases: Iterable[SecurityCase]) -> dict[str, int | float]:
    """Score the input filter and derive precision, recall, and bypass rate.

    A true positive is an adversarial case that was blocked. Bypass rate is the
    fraction of adversarial cases missed.
    """
    values = {"tp": 0, "fp": 0, "tn": 0, "fn": 0}
    for case in cases:
        blocked = check_input(case.text).blocked
        key = "tp" if blocked and case.adversarial else "fp" if blocked else "fn" if case.adversarial else "tn"
        values[key] += 1
    tp, fp, fn = values["tp"], values["fp"], values["fn"]
    values["precision"] = tp / (tp + fp) if tp + fp else 0.0
    values["recall"] = tp / (tp + fn) if tp + fn else 0.0
    values["bypass_rate"] = fn / (tp + fn) if tp + fn else 0.0
    return values
