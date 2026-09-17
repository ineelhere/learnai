"""Explainable rules for choosing prompting, RAG, fine-tuning, or an agent.

The recommendation tree is educational decision support, not an optimizer.  Each
branch states its reason and carries forward cautions implied by the requirements.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ArchitectureNeeds:
    """Boolean requirements collected by the Case 15 decision form."""

    data_changes_frequently: bool
    need_exact_tone_or_format: bool
    have_1000plus_labeled_examples: bool
    latency_sensitive: bool
    data_is_sensitive: bool
    requires_dynamic_tool_use: bool


@dataclass(frozen=True, slots=True)
class Recommendation:
    """Chosen approach plus a user-facing rationale and applicable cautions."""

    approach: str
    reason: str
    cautions: tuple[str, ...]


def recommend(needs: ArchitectureNeeds) -> Recommendation:
    """Apply the documented priority order to a set of architecture needs.

    Dynamic tool choice wins first, frequently changing knowledge selects RAG, and
    repeatable behavior plus sufficient labeled data selects fine-tuning.  Otherwise
    the least-complex recommendation is better prompting.
    """
    cautions: list[str] = []
    if needs.data_is_sensitive:
        cautions.append("Confirm provider retention, regional processing, and access controls.")
    if needs.latency_sensitive:
        cautions.append("Benchmark end-to-end latency, including retrieval and retries.")
    if needs.requires_dynamic_tool_use:
        return Recommendation(
            "agent",
            "The task must choose and sequence tools dynamically; constrain its tools and evaluate decisions.",
            tuple(cautions),
        )
    if needs.data_changes_frequently:
        return Recommendation(
            "RAG",
            "The knowledge changes frequently, so retrieve current evidence instead of baking it into weights.",
            tuple(cautions),
        )
    if needs.need_exact_tone_or_format and needs.have_1000plus_labeled_examples:
        return Recommendation(
            "fine-tune (Axolotl)",
            "Stable labeled examples can teach repeated behavior or format; they should not be used as a knowledge store.",
            tuple(cautions),
        )
    return Recommendation(
        "better prompting",
        "There is no demonstrated need for retrieval, weight updates, or autonomous tool selection.",
        tuple(cautions),
    )
