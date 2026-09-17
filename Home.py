"""Streamlit landing page and navigation index for the complete case sequence.

This module contains presentation code only.  Importing it under Streamlit renders
the project summary, its privacy expectations, and links to every interactive case
and companion notebook.  Reusable behavior belongs in :mod:`field_manual`.
"""

import streamlit as st

from field_manual.config import DEFAULT_MODEL
from field_manual.ui import PHASES, configure_page

configure_page("Home", "🧭")

st.title("The Field Manual")
st.subheader("Python starter + 20 AI engineering cases. Evidence instead of vibes.")
st.write(
    "One application that grows from a traced Gemini request into a measured RAG system "
    "with tools, MCP, evals, security controls, observability, and explicit cost trade-offs."
)

left, middle, right = st.columns(3)
left.metric("Cases", "20 + starter")
middle.metric("Default model", DEFAULT_MODEL)
right.metric("Public generation", "BYOK")

st.info(
    "Local pages need no API key. Live generation pages ask for your Gemini key and keep it "
    "only in Streamlit session memory. Traces contain hashes and lengths, never full prompts or keys."
)

with st.expander("How to learn with this app", expanded=True):
    st.markdown(
        """
Each case combines an idea, a small experiment, and evidence you can inspect. Open
**📖 Learn the idea and read the code** near the top of any case before using its
controls. That guide has three parts:

1. **Concept & flow** explains why the technique exists and follows data through the app.
2. **Code walkthrough** shows a focused Python excerpt and explains the important syntax.
3. **Try it & reflect** changes one variable at a time and states what the result can—and cannot—prove.

The path printed below each snippet names the canonical implementation. For a
file-by-file maintainer view, read `docs/code_reference.md`; for runnable practice,
use the matching notebook. Start with Python Foundations if callbacks, dataclasses,
type hints, exceptions, JSON, async code, or tests are unfamiliar.

| UI element | How to interpret it |
|---|---|
| Password field | Session-only BYOK input; it is not evaluation data or a saved setting. |
| Button | Starts an external or deliberately bounded experiment; no click means no request. |
| Slider / toggle | An experimental parameter. Change one at a time when comparing results. |
| Metric | One observation under the displayed inputs—not a universal benchmark. |
| Data table / evidence expander | Inspectable intermediate data used to explain a result. |
| Warning / error | A failed check, limitation, or operating risk; read it as part of the result. |
| Trace ID | A correlation handle for redacted execution metadata, not a stored prompt. |

Local-only cases may recompute immediately when a control changes because Streamlit
reruns the page top to bottom. Provider-backed cases use an explicit button so a
widget change does not spend tokens by itself.
"""
    )

st.header("Start here · Python foundations")
st.page_link(
    "pages/00_Python_Foundations.py",
    label="Python needed for this project",
    icon="🐍",
)
st.link_button(
    "Open the companion notebook in Colab",
    "https://colab.research.google.com/github/ineelhere/learnai/blob/main/"
    "notebooks/00_python_foundations.ipynb",
)
st.caption("Repository-wide guide: `docs/code_reference.md` · Notebook index: `notebooks/README.md`")

PAGES = [
    (1, "Deploy First"), (2, "Trace the API"), (3, "Tokens"), (4, "Context Precedence"),
    (5, "Structured Output"), (6, "Semantic Search"), (7, "RAG with Citations"),
    (8, "RAG Parameters"), (9, "Tool Calling"), (10, "Agent vs Pipeline"),
    (11, "MCP Boundary"), (12, "Evaluation Harness"), (13, "Break My AI"),
    (14, "Guardrail Test Bench"), (15, "Architecture Decision"),
    (16, "Model Comparison"), (17, "Trace Viewer"), (18, "System Architecture"),
    (19, "Cost Explorer"), (20, "Final Evidence Review"),
]
NOTEBOOKS = {
    1: "01_first_call.ipynb", 2: "02_api_tracing.ipynb", 3: "03_tokens.ipynb",
    4: "04_context_precedence.ipynb", 5: "05_structured_output.ipynb",
    6: "06_semantic_search.ipynb", 7: "07_rag.ipynb", 8: "08_rag_parameters.ipynb",
    9: "09_tool_calling.ipynb", 10: "10_agent_vs_pipeline.ipynb", 11: "11_mcp.ipynb",
    12: "12_evals.ipynb", 13: "13_prompt_injection.ipynb", 14: "14_guardrails.ipynb",
    15: "15_architecture_choice.ipynb", 16: "16_model_comparison.ipynb",
    17: "17_observability.ipynb", 18: "18_architecture.ipynb", 19: "19_cost.ipynb",
    20: "20_final_review.ipynb",
}

for phase, case_numbers in PHASES.items():
    st.header(phase)
    columns = st.columns(2)
    for position, number in enumerate(case_numbers):
        title = dict(PAGES)[number]
        filename = f"pages/{number:02d}_{title.replace(' ', '_')}.py"
        columns[position % 2].page_link(filename, label=f"Case {number:02d} · {title}", icon="📄")
        columns[position % 2].caption(f"Notebook: `notebooks/{NOTEBOOKS[number]}`")

st.divider()
st.caption("Use the sidebar or the case links above. The source roadmap remains in steps.html.")
