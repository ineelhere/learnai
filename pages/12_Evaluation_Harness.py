"""Case 12 UI: run versioned RAG cases and separate three correctness signals."""

import pandas as pd
import streamlit as st

from field_manual.evals import load_cases, run_suite, serialise
from field_manual.gemini import GeminiGateway
from field_manual.page_support import cached_rag, run_and_report
from field_manual.ui import (
    byok_controls,
    case_header,
    configure_page,
    learning_guide,
    metric_row,
    require_key,
)

configure_page("Case 12 · Evaluation Harness", "📊")
case_header(12, "The demo looked good. The scorecard disagreed.", "Run versioned cases and keep retrieval, answer, and citation failures separate.")
learning_guide(12)

cases = load_cases()
api_key, model = byok_controls("case-12")
limit = st.slider("Cases to run", 1, len(cases), min(5, len(cases)))
st.caption(f"Dataset: data/evals/cases_v1.jsonl · {len(cases)} total fixed cases")

if st.button("Run evaluation", type="primary") and require_key(api_key):
    results = run_and_report(lambda: run_suite(cases[:limit], cached_rag(), GeminiGateway(api_key, model)))
    if results:
        st.session_state["case12-results"] = serialise(results)

rows = st.session_state.get("case12-results", [])
if rows:
    frame = pd.DataFrame(rows)
    metric_row([
        ("Pass rate", f"{frame['passed'].mean():.0%}"),
        ("Retrieval", f"{frame['retrieval_correct'].mean():.0%}"),
        ("Answer", f"{frame['answer_correct'].mean():.0%}"),
        ("Citation", f"{frame['citation_correct'].mean():.0%}"),
    ])
    st.bar_chart(frame.groupby("category")["passed"].mean())
    st.dataframe(frame.drop(columns=["answer"]), use_container_width=True, hide_index=True)
else:
    st.info("No result artifact is bundled. Run the suite to create evidence with your own model and key.")
