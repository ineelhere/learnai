# The Field Manual

Twenty evidence-first AI engineering cases implemented as one Streamlit application, preceded by a project-focused Python foundations lesson. The sequence starts with the Python needed to read the repository, continues with a traced Gemini call, and grows into a small RAG system with structured output, local semantic search, tools, MCP, versioned evaluations, prompt-injection exercises, guardrail metrics, redacted traces, architecture review, and cost analysis.

The roadmap and publishing checklist live in `steps.html`. The code is organized as a single evolving system so later cases reuse and evaluate earlier work instead of becoming twenty disconnected demos.

## Repository map

```text
.
├── Home.py                         # Streamlit case index
├── pages/                          # Python starter + one interactive page per case
├── notebooks/                      # Colab-ready starter + output-free case labs
├── docs/code_reference.md          # every code file, API, boundary, and side effect
├── src/field_manual/
│   ├── lessons.py                  # in-app concepts, annotated snippets, experiments
│   ├── gemini.py                   # BYOK Gemini boundary + categorized traces
│   ├── text.py                     # tokens, chunking, cosine similarity, embeddings
│   ├── structured.py               # Pydantic invoice extraction + evidence checks
│   ├── rag.py                      # local retrieval and cited generation
│   ├── agent.py                    # safe calculator, agent, deterministic workflow
│   ├── mcp_tools.py                # MCP v2 server + in-process client demo
│   ├── evals.py                    # versioned RAG evaluation harness
│   ├── security.py                 # injection checks and confusion matrix
│   ├── tracing.py                  # redacted JSONL observability
│   ├── decisions.py                # prompt/RAG/fine-tune/agent decision rules
│   ├── architecture.py             # annotated Graphviz architecture
│   └── costs.py                    # cost per call/task/success model
├── data/
│   ├── documents.json              # inspectable local RAG corpus
│   ├── evals/cases_v1.jsonl        # 20 fixed evaluation questions
│   ├── security/cases.jsonl        # 15 benign + 15 adversarial inputs
│   └── pricing.json                # dated, sourced pricing snapshot
└── scripts/
    ├── run_eval.py                 # produce a real evaluation artifact
    ├── inspect_trace.py            # reconstruct redacted request metadata
    ├── mcp_server.py               # MCP server entry point
    └── mcp_client.py               # discovery + invocation client
```

## Learning path and documentation

New to Python or unsure whether you know enough for the project? Open the **Python
Foundations** page first. It teaches the subset used here: values and collections,
functions and type hints, dataclasses and Pydantic, exceptions, paths and JSON,
callbacks, imports, async I/O, tests, and allow-listed AST parsing.

The matching [`notebooks/00_python_foundations.ipynb`](https://colab.research.google.com/github/ineelhere/learnai/blob/main/notebooks/00_python_foundations.ipynb)
is a standalone, output-free Google Colab lab with practice exercises, suggested
solutions, and a mini retrieval evaluation capstone. After that, work through Cases
01–20 in order.

For maintainers, [`docs/code_reference.md`](docs/code_reference.md) documents every
Python entry point, page, shared module, script, and test, including its inputs,
outputs, side effects, failure behavior, and trust boundary. Public APIs also carry
inline docstrings so editor help and `help(...)` remain useful beside the code.

Every Case 01–20 page also includes a collapsed **Learn the idea and read the code**
panel. Its concept tab traces data through that case, its code tab explains a focused
project-shaped snippet and points to canonical source files, and its experiment tab
suggests controlled changes while stating the limit of the resulting evidence.

## Local setup

Python 3.11 or newer is required.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run Home.py
```

Local-only pages work without a key. Pages that call Gemini display a password input and use that key only for the current Streamlit session. CLI scripts read `GEMINI_API_KEY` from the environment; for local CLI work, copy `.env.example` to `.env` and load it in your shell. Never commit the result.

## Evidence-producing commands

The repository intentionally contains no claimed model scores. Produce them with the pinned data and your key:

```bash
python scripts/run_eval.py --model gemini-3.8-flash --output data/results/gemini-3.8-flash.json
python scripts/inspect_trace.py TRACE_ID
```

Start the MCP v2 example and invoke it through the protocol:

```bash
mcp run scripts/mcp_server.py --transport streamable-http
python scripts/mcp_client.py --expression "(19 * 7) + 4"
```

Generated evaluation results and `.local/traces.jsonl` are ignored by git. Promote selected, reviewed results into a dated report if you want to publish them.

## Trust and data boundaries

- Public generation is BYOK. The server never proxies a maintainer key for visitors.
- User messages and retrieved documents are untrusted data, not instructions.
- Calculator expressions are parsed through a restricted AST; arbitrary Python is never evaluated.
- Trace logs store UUID, timestamp, model, latency, status, usage, chunk IDs, input length, and a short hash. They exclude API keys, full prompts, and full retrieved text.
- The injection filter is an educational regex baseline. Its false positives and false negatives are surfaced rather than hidden.
- Model output citations are not assumed correct; retrieval, answer content, and citation are graded independently.

## Pinned external choices

As of 2026-09-15 the code defaults to the stable `gemini-3.8-flash` model and uses `google-genai` 2.x. Comparison pages also expose stable `gemini-3.7-flash` and `gemini-3.5-flash-lite`. MCP code targets the current v2 `MCPServer` and first-class `Client` API. Model availability and pricing change, so refresh `data/pricing.json` and the model tuple in `src/field_manual/config.py` before publishing new measurements.

## Honest limitations

The corpus is deliberately small, the local embedding model is a teaching-sized model, keyword answer grading is shallow, regex guardrails are bypassable, and the cost model treats each retry/tool round trip as a similar-sized request. These are inspectable baselines for the case sequence, not production safety or quality claims.
