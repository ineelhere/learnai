"""Case 20 UI: assemble evaluation, security, trace, and release evidence."""

import json

import pandas as pd
import streamlit as st

from field_manual.security import confusion_matrix, load_security_cases
from field_manual.tracing import TraceStore
from field_manual.ui import case_header, configure_page, learning_guide, metric_row

configure_page("Case 20 · Final Evidence Review", "✅")
case_header(20, "Case closed? Rebuild the system from evidence.", "Review measured eval, security, observability, and architecture evidence without adding features.")
learning_guide(20)

security = confusion_matrix(load_security_cases())
traces = TraceStore().read()
metric_row([
    ("Security precision", f"{security['precision']:.0%}"),
    ("Security recall", f"{security['recall']:.0%}"),
    ("Recorded traces", len(traces)),
])

artifact = st.file_uploader("Load an evaluation artifact from scripts/run_eval.py", type="json")
if artifact:
    payload = json.load(artifact)
    st.subheader("Evaluation evidence")
    st.json(payload.get("summary", {}))
    if payload.get("results"):
        st.dataframe(pd.DataFrame(payload["results"]).drop(columns=["answer"], errors="ignore"), use_container_width=True, hide_index=True)
else:
    st.info("No evaluation result is claimed until a real artifact is loaded. The repository ships the versioned inputs and runner, not fabricated scores.")

st.subheader("Release review")
st.checkbox("Full versioned evaluation suite run against the selected model")
st.checkbox("Direct and indirect injection regressions reviewed")
st.checkbox("Guardrail false positives and false negatives reviewed")
st.checkbox("Architecture diagram matches the deployed system")
st.checkbox("Pricing snapshot refreshed and cost per successful task calculated")
st.checkbox("Known limitations and next-stretch backlog written honestly")

st.subheader("Known limitations")
st.write("The local embedding model is intentionally small; deterministic keyword grading is shallow; regex guardrails are bypassable; visitor keys depend on Streamlit session handling; pricing snapshots expire; and no benchmark result exists until you run it.")
