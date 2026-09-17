"""Case 08 UI: vary chunk size, overlap, and top-k while holding the query fixed."""

import pandas as pd
import streamlit as st

from field_manual.page_support import cached_rag
from field_manual.rag import load_documents, make_chunks
from field_manual.ui import case_header, configure_page, learning_guide, metric_row

configure_page("Case 08 · RAG Parameters", "🎛️")
case_header(8, "I changed one number and broke RAG.", "Treat chunk size, overlap, and top-k as measurable parameters.")
learning_guide(8)

question = st.text_input("Retrieval query", "How should a guardrail be evaluated?")
left, middle, right = st.columns(3)
chunk_size = left.slider("Chunk size (words)", 30, 180, 120, 10)
overlap = middle.slider("Overlap (words)", 0, min(50, chunk_size - 1), min(20, chunk_size - 1), 5)
top_k = right.slider("Top k", 1, 8, 3)

chunks = make_chunks(load_documents(), chunk_size, overlap)
metric_row([("Chunks", len(chunks)), ("Context candidates", top_k), ("Overlap", overlap)])
rag = cached_rag(chunk_size, overlap)
hits = rag.retrieve(question, top_k)
st.dataframe(pd.DataFrame([{
    "rank": rank,
    "chunk_id": chunk.id,
    "title": chunk.title,
    "score": round(score, 4),
    "preview": chunk.text[:180],
} for rank, (chunk, score) in enumerate(hits, start=1)]), use_container_width=True, hide_index=True)
st.caption("Hold the query fixed while changing one parameter. Evaluation—not visual preference—chooses the default.")
