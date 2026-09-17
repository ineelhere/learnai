"""Case 17 UI: browse and reconstruct requests from redacted trace metadata."""

import pandas as pd
import streamlit as st

from field_manual.tracing import TraceStore, summarize_trace, traces_frame
from field_manual.ui import case_header, configure_page, learning_guide

configure_page("Case 17 · Trace Viewer", "🔭")
case_header(17, "The model answered. The system left no evidence.", "Reconstruct a request from metadata without storing sensitive prompt or retrieval content.")
learning_guide(17)

records = list(reversed(TraceStore().read(limit=100)))
if not records:
    st.info("No local traces yet. Run any BYOK generation case, then return here.")
else:
    st.dataframe(pd.DataFrame(traces_frame(records)), use_container_width=True, hide_index=True)
    trace_id = st.selectbox("Inspect trace", [row["trace_id"] for row in records])
    selected = next(row for row in records if row["trace_id"] == trace_id)
    st.json(summarize_trace(selected))

st.caption("Stored: IDs, timestamps, model, latency, status, token counts, input length/hash, and retrieved IDs. Excluded: keys, full prompts, and full chunks.")
