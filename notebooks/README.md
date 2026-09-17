# Case notebooks

The Case 01–20 notebooks are intentionally thin entry points into the canonical modules under `src/field_manual`. This prevents the Streamlit application and notebooks from drifting into two implementations. Case 00 is different by design: it is a self-contained Python foundations course with exercises and solutions for learners who are not yet comfortable reading the project.

[Open the Python foundations notebook in Google Colab](https://colab.research.google.com/github/ineelhere/learnai/blob/main/notebooks/00_python_foundations.ipynb).
It is self-contained: explanatory Markdown precedes each code example, **Try it**
prompts provide practice, suggested solutions are kept near the end, and a mini
retrieval-evaluation capstone combines collections, functions, dataclasses, search,
and metrics. Its final reading map connects each Python feature to canonical project
source rather than duplicating the application implementation.

Launch Jupyter from the repository root, or clone the repository in Colab and change into the clone first. Then run the install cell (`%pip install -q -e .`) once. Live-generation notebooks request a Gemini key with `getpass`; the key is not written into the notebook.

| Cases | Focus |
|---|---|
| 00 | Python values, collections, functions, typing, models, files, errors, async, tests, and safe parsing |
| 01–04 | deployment, API tracing, tokens, context |
| 05–08 | structured output, embeddings, RAG, retrieval parameters |
| 09–12 | tools, workflows, MCP, evals |
| 13–16 | injection, guardrails, architecture choice, model comparison |
| 17–20 | traces, architecture, cost, final evidence review |
