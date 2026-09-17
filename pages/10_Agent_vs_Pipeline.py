"""Case 10 UI: compare agentic tool choice with deterministic arithmetic routing."""

import streamlit as st

from field_manual.agent import agent_answer, pipeline_answer
from field_manual.gemini import GeminiGateway
from field_manual.page_support import run_and_report
from field_manual.ui import byok_controls, case_header, configure_page, learning_guide, require_key

configure_page("Case 10 · Agent vs Pipeline", "⚖️")
case_header(10, "The agent lost to an if-statement.", "Compare autonomy and deterministic routing on the same input and metrics.")
learning_guide(10)

api_key, model = byok_controls("case-10")
question = st.text_input("Same question for both approaches", "Calculate (48 / 6) + 11")

if st.button("Run head-to-head", type="primary") and require_key(api_key):
    gateway = GeminiGateway(api_key, model)
    output = run_and_report(lambda: (agent_answer(question, gateway), pipeline_answer(question, gateway)))
    if output:
        agent, pipeline = output
        for column, title, result in zip(st.columns(2), ("Tool-calling agent", "Deterministic pipeline"), output, strict=True):
            with column:
                st.subheader(title)
                st.write(result.answer)
                st.metric("Latency", f"{result.latency_ms:.0f} ms")
                st.metric("LLM calls", result.llm_calls)
                st.metric("Tool calls", result.tool_calls)
        st.caption("One input is an illustration. Use a fixed labeled set before drawing a conclusion.")
