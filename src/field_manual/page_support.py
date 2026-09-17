"""Shared Streamlit adapters for caching, error reporting, and retrieval display."""

from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

import streamlit as st

from .rag import RagPipeline, load_documents

T = TypeVar("T")


@st.cache_resource(show_spinner="Loading local embedding model…")
def cached_rag(chunk_size: int = 120, chunk_overlap: int = 20) -> RagPipeline:
    """Build and cache a local RAG pipeline for one chunking configuration."""
    return RagPipeline.from_documents(load_documents(), chunk_size, chunk_overlap)


def run_and_report(action: Callable[[], T]) -> T | None:
    """Run a UI action under a spinner and render exceptions instead of crashing.

    ``None`` is the failure sentinel, so actions used here should return a different
    value on success. This is a teaching/UI convenience, not production logging.
    """
    try:
        with st.spinner("Running experiment…"):
            return action()
    except Exception as error:
        st.error(f"{error.__class__.__name__}: {error}")
        return None


def show_retrieved(hits: list[tuple[object, float]]) -> None:
    """Render scored retrieval hits as expandable evidence blocks."""
    for chunk, score in hits:
        with st.expander(f"{chunk.id} · similarity {score:.3f}"):
            st.caption(chunk.title)
            st.write(chunk.text)
