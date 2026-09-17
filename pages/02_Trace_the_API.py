"""Case 02 UI: make one Gemini request and inspect its sanitized trace metadata."""

import streamlit as st

from field_manual.gemini import GeminiGateway, sanitized_result
from field_manual.page_support import run_and_report
from field_manual.ui import byok_controls, case_header, configure_page, learning_guide, require_key

configure_page("Case 02 · Trace the API", "🔎")
case_header(2, "The request succeeded. The system didn't.", "Observe latency, usage, status, and categorized failures instead of trusting a status code.")
learning_guide(2)

api_key, model = byok_controls("case-02")
prompt = st.text_area("Request", "Explain the difference between an HTTP success and a correct system response.")

if st.button("Send and trace", type="primary") and require_key(api_key):
    result = run_and_report(lambda: GeminiGateway(api_key, model).generate(prompt))
    if result:
        st.write(result.text)
        st.json(sanitized_result(result))

st.caption("Try an invalid key deliberately: the remote failure is categorized and traced. Empty prompts are rejected locally before any request is sent.")
