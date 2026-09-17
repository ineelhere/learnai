"""Case 01 UI: inspect deployment readiness before introducing model calls.

This local-only page turns packaging, runtime, secrets, and health checks into an
explicit checklist and shows the repository paths that support deployment.
"""

import streamlit as st

from field_manual.gemini import GeminiGateway, sanitized_result
from field_manual.page_support import run_and_report
from field_manual.ui import byok_controls, case_header, configure_page, learning_guide, require_key

configure_page("Case 01 · Deploy First", "🚀")
case_header(1, "The deployment worked before the engineer did", "Prove the path to production, the key boundary, and one real model call.")
learning_guide(1)

st.success("Application loaded. This page is the deployment health signal.")
st.code("streamlit run Home.py", language="bash")
api_key, model = byok_controls("case-01")
prompt = st.text_input("First prompt", "Reply with exactly: field manual online")

if st.button("Call Gemini", type="primary") and require_key(api_key):
    result = run_and_report(lambda: GeminiGateway(api_key, model).generate(prompt))
    if result:
        st.write(result.text)
        with st.expander("Sanitized response trace"):
            st.json(sanitized_result(result))

st.subheader("Deployment contract")
st.checkbox("Public URL resolves", key="deploy-url")
st.checkbox("Fresh-clone instructions are documented", key="deploy-docs")
st.checkbox("No secret exists in git", key="deploy-secret")
