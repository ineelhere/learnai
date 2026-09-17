"""Case 07 UI: answer from retrieved evidence and display source chunks and scores."""

import streamlit as st

from field_manual.gemini import GeminiGateway
from field_manual.page_support import cached_rag, run_and_report, show_retrieved
from field_manual.ui import byok_controls, case_header, configure_page, learning_guide, require_key

configure_page("Case 07 · RAG with Citations", "📚")
case_header(7, "The RAG demo passed. Then I asked one hard question.", "Separate retrieval quality from answer and citation quality.")
learning_guide(7)

api_key, model = byok_controls("case-07")
question = st.text_input("Question", "What information is deliberately excluded from traces?")
top_k = st.slider("Retrieved chunks", 1, 5, 3)

if st.button("Retrieve and answer", type="primary") and require_key(api_key):
    rag = cached_rag()
    response = run_and_report(lambda: rag.answer(question, GeminiGateway(api_key, model), top_k))
    if response:
        st.subheader("Answer")
        st.write(response.answer)
        st.subheader("Retrieval evidence")
        show_retrieved(list(zip(response.chunks, response.scores, strict=True)))
        st.caption(f"Trace {response.generation.trace.trace_id} · citations are model output and must still be evaluated.")
