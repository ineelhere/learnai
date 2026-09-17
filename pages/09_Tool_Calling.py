"""Case 09 UI: let Gemini select the narrow calculator tool and report call counts."""

import streamlit as st

from field_manual.agent import agent_answer
from field_manual.gemini import GeminiGateway
from field_manual.page_support import run_and_report
from field_manual.ui import (
    byok_controls,
    case_header,
    configure_page,
    learning_guide,
    metric_row,
    require_key,
)

configure_page("Case 09 · Tool Calling", "🧰")
case_header(9, "The model called a tool. The tool did the math.", "Let the model select a narrow capability while application code executes validated arguments.")
learning_guide(9)

api_key, model = byok_controls("case-09")
question = st.chat_input("Ask a question, for example: What is (19 * 7) + 4?")

if question:
    with st.chat_message("user"):
        st.write(question)
    if require_key(api_key):
        response = run_and_report(lambda: agent_answer(question, GeminiGateway(api_key, model)))
        if response:
            with st.chat_message("assistant"):
                if response.tool_calls:
                    st.status(f"Calculator called {response.tool_calls} time(s)", state="complete")
                else:
                    st.caption("No tool selected.")
                st.write(response.answer)
            metric_row([("LLM calls", response.llm_calls), ("Tool calls", response.tool_calls), ("Latency ms", response.latency_ms)])
