"""Transparent token-cost estimates used by the Case 19 cost explorer.

Prices are dated input data rather than live provider claims.  The deliberately
simple multiplier makes retry and tool-round-trip assumptions visible to learners.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .config import DATA_DIR


@dataclass(frozen=True, slots=True)
class Price:
    """Per-million-token rates and provenance for one model snapshot."""

    input_per_million: float
    output_per_million: float
    as_of: str
    source: str


@dataclass(frozen=True, slots=True)
class Usage:
    """Token usage and extra attempts attributable to one logical task."""

    input_tokens: int
    output_tokens: int
    retries: int = 0
    tool_round_trips: int = 0
    successful: bool = True


def load_prices(path: Path = DATA_DIR / "pricing.json") -> dict[str, Price]:
    """Load model-keyed pricing records from a UTF-8 JSON document."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    return {model: Price(**details) for model, details in raw.items()}


def estimate_call_cost(usage: Usage, price: Price) -> float:
    """Estimate task cost using token rates and the explicit attempt multiplier.

    Each retry and tool round trip is modeled as another request of the same size.
    This approximation is intentionally inspectable and should be replaced with
    measured per-call usage for production accounting.
    """
    base = (usage.input_tokens * price.input_per_million + usage.output_tokens * price.output_per_million) / 1_000_000
    multiplier = 1 + usage.retries + usage.tool_round_trips
    return base * multiplier


def cost_per_success(usages: list[Usage], price: Price) -> float | None:
    """Divide the cost of all attempts by successful outcomes, or return ``None``."""
    successes = sum(item.successful for item in usages)
    if not successes:
        return None
    return sum(estimate_call_cost(item, price) for item in usages) / successes
