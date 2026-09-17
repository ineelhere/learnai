"""Case 11 UI: contrast direct invocation with MCP discovery and invocation."""

import asyncio

import streamlit as st

from field_manual.agent import calculator
from field_manual.mcp_tools import inspect_in_process
from field_manual.page_support import run_and_report
from field_manual.ui import case_header, configure_page, learning_guide

configure_page("Case 11 · MCP Boundary", "🔌")
case_header(11, "MCP is not a synonym for tool calling.", "Compare a direct function call with protocol discovery and invocation.")
learning_guide(11)

left, right = st.columns(2)
with left:
    st.subheader("Direct calling")
    st.code("question → known function schema → validate → call → result")
    st.write("The application already knows which function exists and imports it directly.")
with right:
    st.subheader("MCP")
    st.code("connect → negotiate → discover tools → select → invoke → structured result")
    st.write("The client discovers capabilities across a standardized boundary and transport.")

expression = st.text_input("Expression", "(19 * 7) + 4")
if st.button("Compare invocation paths", type="primary"):
    output = run_and_report(lambda: {
        "direct_result": calculator(expression),
        "mcp_result": asyncio.run(inspect_in_process(expression)),
    })
    if output:
        st.json(output)

st.warning("MCP standardizes discovery and invocation. It does not authorize tools, validate business intent, or make returned data trustworthy.")
