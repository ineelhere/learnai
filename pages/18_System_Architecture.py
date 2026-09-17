"""Case 18 UI: render system boundaries, data flows, and failure containment."""

import streamlit as st

from field_manual.architecture import COMPONENT_FAILURES, system_graph
from field_manual.ui import case_header, configure_page, learning_guide

configure_page("Case 18 · System Architecture", "🏗️")
case_header(18, "The architecture looked clever. It was operationally ugly.", "Make trust boundaries, data flow, and failure containment visible.")
learning_guide(18)

st.graphviz_chart(system_graph(), use_container_width=True)
st.subheader("Failure containment")
for component, failure in COMPONENT_FAILURES.items():
    with st.expander(component):
        st.write(failure)

st.error("Red boundary: untrusted input or external provider.")
st.warning("Gold boundary: policy enforcement that can produce false positives or negatives.")
st.success("Cyan boundary: evidence used to diagnose and gate releases.")
