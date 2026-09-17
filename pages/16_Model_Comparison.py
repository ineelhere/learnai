"""Case 16 UI: compare pinned models while keeping evaluation inputs unchanged."""

import pandas as pd
import streamlit as st

from field_manual.config import MODEL_CANDIDATES
from field_manual.evals import load_cases, run_suite, summary
from field_manual.gemini import GeminiGateway
from field_manual.page_support import cached_rag, run_and_report
from field_manual.ui import byok_controls, case_header, configure_page, learning_guide, require_key

configure_page("Case 16 · Model Comparison", "🧪")
case_header(16, "Same case. Different Gemini model. Different diagnosis.", "Hold prompts and data fixed while model ID is the only variable.")
learning_guide(16)

api_key, _ = byok_controls("case-16")
models = st.multiselect("Models", MODEL_CANDIDATES, default=list(MODEL_CANDIDATES[:2]))
limit = st.slider("Evaluation cases per model", 1, 5, 3)

if st.button("Run controlled comparison", type="primary") and require_key(api_key) and models:
    cases, rag = load_cases()[:limit], cached_rag()

    def compare() -> list[dict[str, str | float | int]]:
        """Run one controlled suite per model and return display-ready measurements."""
        rows = []
        for model in models:
            results = run_suite(cases, rag, GeminiGateway(api_key, model))
            metrics = summary(results)
            rows.append({
                "model": model,
                "pass_rate": metrics["pass_rate"],
                "average_latency_ms": round(sum(item.latency_ms for item in results) / len(results), 2),
                "input_tokens": sum(item.input_tokens for item in results),
                "output_tokens": sum(item.output_tokens for item in results),
            })
        return rows

    rows = run_and_report(compare)
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        st.caption("No universal winner is declared: quality, latency, usage, tunability, and data policy are separate axes.")
