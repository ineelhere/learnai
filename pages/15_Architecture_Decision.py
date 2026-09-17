"""Case 15 UI: turn operating requirements into an explainable architecture choice."""

import streamlit as st

from field_manual.decisions import ArchitectureNeeds, recommend
from field_manual.ui import case_header, configure_page, learning_guide

configure_page("Case 15 · Architecture Decision", "🧭")
case_header(15, "Fine-tune or don't. Diagnose it first.", "Choose an approach from requirements rather than fashion.")
learning_guide(15)

with st.form("decision-form"):
    changing = st.toggle("Knowledge changes frequently")
    exact = st.toggle("Need a repeated exact tone or output format")
    examples = st.toggle("Have at least 1,000 high-quality labeled examples")
    latency = st.toggle("Latency is a hard constraint")
    sensitive = st.toggle("Data is sensitive")
    dynamic = st.toggle("The system must choose tools dynamically")
    submitted = st.form_submit_button("Recommend", type="primary")

if submitted:
    result = recommend(ArchitectureNeeds(changing, exact, examples, latency, sensitive, dynamic))
    st.subheader(result.approach)
    st.write(result.reason)
    for caution in result.cautions:
        st.warning(caution)

st.caption("This tool narrows a design conversation. Evals and operating constraints still decide the architecture.")
