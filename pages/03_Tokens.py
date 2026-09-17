"""Case 03 UI: compare local tokenization details with provider token counts."""

import pandas as pd
import streamlit as st

from field_manual.text import token_report
from field_manual.ui import case_header, configure_page, learning_guide, metric_row

configure_page("Case 03 · Tokens", "✂️")
case_header(3, "The sentence was not a sentence anymore", "Inspect token boundaries and measure how input shape changes context usage.")
learning_guide(3)

text = st.text_area("Text", "A short sentence is not necessarily a short token sequence.", height=160)
report = token_report(text)
metric_row([
    ("Characters", report["characters"]),
    ("Tokens", report["token_count"]),
    ("Characters / token", report["characters_per_token"]),
])
st.dataframe(pd.DataFrame(report["tokens"]), use_container_width=True, hide_index=True)
st.caption("This local visualizer uses cl100k_base for a reproducible tokenization lesson. Gemini's exact billable count is available through its API on BYOK pages.")
