"""Case 06 UI: compare lexical overlap with local embedding-based retrieval."""

import pandas as pd
import streamlit as st

from field_manual.text import SemanticIndex, lexical_similarity
from field_manual.ui import case_header, configure_page, learning_guide

configure_page("Case 06 · Semantic Search", "🧲")
case_header(6, "The right answer had none of the right words.", "Compare literal word overlap with locally computed embedding similarity.")
learning_guide(6)

CORPUS = [
    "The automobile would not start this morning.",
    "My car failed to turn over at dawn.",
    "A feline rested on the warm windowsill.",
    "The cat slept beside the sunny glass.",
    "The quarterly invoice remains unpaid.",
    "Payment for the last three months is overdue.",
    "Engineers deploy the service after tests pass.",
    "The recipe needs two cups of flour.",
    "A storm delayed every departing flight.",
    "The database replica is several minutes behind.",
    "Customers can reset passwords from account settings.",
    "The museum closes early on Sundays.",
    "Vector search compares points using distance.",
    "A deterministic workflow follows a known path.",
    "Sensitive values must not enter application logs.",
]

query = st.text_input("Query", "Why didn't my vehicle turn on?")
top_k = st.slider("Top k", 1, 10, 5)

@st.cache_resource(show_spinner="Loading local embedding model…")
def index() -> SemanticIndex:
    """Build the fixed local index once and reuse it across Streamlit reruns."""
    return SemanticIndex(CORPUS)

if query:
    hits = index().search(query, top_k)
    rows = [{
        "rank": rank,
        "sentence": hit.text,
        "embedding_similarity": round(hit.score, 4),
        "word_overlap": round(lexical_similarity(query, hit.text), 4),
    } for rank, hit in enumerate(hits, start=1)]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
