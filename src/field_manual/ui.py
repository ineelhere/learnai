"""Consistent Streamlit page chrome, BYOK controls, and metric helpers."""

from __future__ import annotations

from typing import Iterable

import streamlit as st

from .config import DEFAULT_MODEL, MODEL_CANDIDATES
from .lessons import get_case_lesson

PHASES = {
    "Origin": range(1, 5),
    "Generation": range(5, 9),
    "Agency": range(9, 13),
    "Security": range(13, 17),
    "Production": range(17, 21),
}


def configure_page(title: str, icon: str = "🧭") -> None:
    """Apply wide layout, a project-qualified title, and the shared page caption."""
    st.set_page_config(page_title=f"{title} · The Field Manual", page_icon=icon, layout="wide")
    st.caption("THE FIELD MANUAL · EVIDENCE OVER VIBES")


def case_header(number: int, title: str, objective: str) -> None:
    """Render a numbered case title, learning objective, and divider."""
    st.title(f"Case {number:02d} · {title}")
    st.write(objective)
    st.divider()


def learning_guide(number: int) -> None:
    """Render an in-depth concept, code, vocabulary, and experiment guide.

    The panel is collapsed by default so returning learners can reach controls
    quickly, while first-time learners can inspect the complete reasoning path.
    Long-form content lives in :mod:`field_manual.lessons`; this helper owns only
    its Streamlit presentation.
    """
    lesson = get_case_lesson(number)
    with st.expander("📖 Learn the idea and read the code"):
        concept, code, experiment = st.tabs(
            ["Concept & flow", "Code walkthrough", "Try it & reflect"]
        )
        with concept:
            st.markdown(lesson.concept)
            st.markdown("#### Mental model")
            for step, description in enumerate(lesson.flow, start=1):
                st.markdown(f"{step}. {description}")
            st.markdown("#### Key terms")
            for term, definition in lesson.terms:
                st.markdown(f"- **{term}:** {definition}")
        with code:
            st.code(lesson.snippet(), language="python")
            st.markdown("#### How to read it")
            for note in lesson.code_notes:
                st.markdown(f"- {note}")
            st.caption(
                "Canonical code to read: "
                + " · ".join(f"`{path}`" for path in lesson.source_files)
            )
        with experiment:
            st.markdown("#### Controlled exercises")
            for step, description in enumerate(lesson.experiments, start=1):
                st.markdown(f"{step}. {description}")
            st.info(lesson.takeaway)


def byok_controls(key: str) -> tuple[str, str]:
    """Render key/model inputs and return the current values.

    ``key`` namespaces Streamlit widget state across pages. The password value is
    session-only in this application and is never written by the helper.
    """
    api_key = st.text_input(
        "Gemini API key",
        type="password",
        key=f"api-key-{key}",
        help="Used only for this browser session and sent directly to Gemini.",
    )
    default_index = MODEL_CANDIDATES.index(DEFAULT_MODEL) if DEFAULT_MODEL in MODEL_CANDIDATES else 0
    model = st.selectbox("Pinned model", MODEL_CANDIDATES, index=default_index)
    return api_key, model


def metric_row(values: Iterable[tuple[str, str | int | float]]) -> None:
    """Render labeled values in equally sized Streamlit columns."""
    items = list(values)
    columns = st.columns(len(items))
    for column, (label, value) in zip(columns, items, strict=True):
        column.metric(label, value)


def require_key(api_key: str) -> bool:
    """Return ``True`` for a non-blank key, otherwise display a warning."""
    if api_key.strip():
        return True
    st.warning("Enter your Gemini key to run this live experiment.")
    return False
