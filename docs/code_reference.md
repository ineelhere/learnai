# Code reference

This guide explains every code file in The Field Manual. It complements inline
docstrings: docstrings answer “what is this API's contract?”, while this guide
answers “where does this file fit, what does it depend on, and what should I change?”

## How the application executes

Streamlit runs `Home.py` or the selected file under `pages/` from top to bottom on
each UI rerun. Pages collect input and render output; reusable behavior lives under
`src/field_manual/`. CLI entry points under `scripts/` call the same package. Lab
notebooks import that package instead of maintaining a second implementation.

```text
browser input
    -> Home.py / pages/*.py             presentation and session state
    -> src/field_manual/*.py            domain behavior and provider adapters
    -> data/*                           versioned corpus, cases, prices
    -> Gemini or MCP when requested     external boundary
    -> .local/traces.jsonl              redacted local metadata
```

Importing a shared module should not call a model or start a server. Expensive or
external work occurs only when a page action, script, or notebook cell calls it.

## How to interpret the application UI

Streamlit reruns the selected page from top to bottom whenever a widget changes.
Local deterministic pages therefore update immediately; model-backed pages place the
provider call behind a button and a non-blank-key check. A password field is a
session-only credential boundary, sliders/toggles are experimental parameters,
metrics are observations under the displayed inputs, and tables/expanders expose
intermediate evidence. Warnings are part of the result, not decorative help text.
Trace IDs correlate redacted metadata and never imply that prompt content was saved.

The shared learning panel appears before the controls on every numbered case. Its
mental-model steps describe what will happen, its code notes explain the relevant
Python, and its exercises encourage changing one variable at a time. This structure
helps distinguish a teaching observation from a benchmark or production claim.

## Application entry point

### `Home.py`

The Streamlit landing page describes the learning system, its BYOK privacy model,
the three-part in-app learning panels, and the five phases. `PAGES` is the display
catalog; `NOTEBOOKS` maps case numbers to lab filenames; `PHASES` comes from
`field_manual.ui`. The Python starter is linked separately because it is prerequisite
material rather than one of the 20 cases.

- Inputs: `DEFAULT_MODEL`, `PHASES`, and fixed page/notebook metadata.
- Outputs: Streamlit titles, metrics, notices, and navigation links.
- Side effects: UI rendering only.
- Change together: a renamed page should also be updated in `PAGES`; a renamed
  notebook should be updated in `NOTEBOOKS` and `notebooks/README.md`.

## Streamlit pages

Page files are intentionally thin composition roots. They decide which widgets to
show and which domain APIs to connect; algorithms should remain in the package so
tests, scripts, and notebooks can reuse them.

| File | Responsibility | Important behavior and boundaries |
|---|---|---|
| `pages/00_Python_Foundations.py` | Prerequisite Python course | Six tabs teach the exact syntax and design patterns used here, followed by a source-reading route. All snippets are displayed as text; the page never evaluates learner input. |
| `pages/01_Deploy_First.py` | Deployment readiness | Presents local checks and repository artifacts without a provider request. It teaches that deployment constraints precede model experimentation. |
| `pages/02_Trace_the_API.py` | First observable model call | Collects a session-only key/model, calls `GeminiGateway`, and shows a sanitized result. Provider errors are rendered by `run_and_report`. |
| `pages/03_Tokens.py` | Token inspection | Uses `token_report` for local token pieces and can compare the provider's model-specific count. Local tokenization and provider billing counts are not assumed identical. |
| `pages/04_Context_Precedence.py` | Context-order experiment | Holds most inputs fixed while varying instruction placement. Results are observations for the selected model, not universal precedence claims. |
| `pages/05_Structured_Output.py` | Invoice extraction | Requests JSON constrained by `Invoice`, validates it, then separately checks source evidence. A valid schema is not treated as factual proof. |
| `pages/06_Semantic_Search.py` | Search comparison | Contrasts lexical overlap with local embedding similarity on the fixed corpus. The first model load may be slow and may download weights. |
| `pages/07_RAG_with_Citations.py` | Cited RAG answer | Retrieves local chunks, sends their IDs/text through the gateway, and displays the exact evidence. Citations are requested, not automatically trusted. |
| `pages/08_RAG_Parameters.py` | Retrieval sensitivity | Varies word chunk size, overlap, and top-k while holding a query fixed. It exposes chunk counts and ranked evidence rather than choosing by appearance. |
| `pages/09_Tool_Calling.py` | Model-selected tool | Gives Gemini a narrow calculator callable and records how many tool calls occurred. Python code validates and executes arguments; the model does not execute code. |
| `pages/10_Agent_vs_Pipeline.py` | Agent/pipeline comparison | Runs model-directed tool choice and deterministic arithmetic routing on the same input, then compares latency and call counts. One example is not a benchmark. |
| `pages/11_MCP_Boundary.py` | Protocol boundary | Compares direct calculator invocation with in-process MCP discovery and invocation. MCP standardizes a boundary but does not grant authorization or trust. |
| `pages/12_Evaluation_Harness.py` | Versioned evaluation | Runs a selected prefix of fixed cases and separately reports retrieval, answer, and citation rates. Results live in session state for reruns. |
| `pages/13_Break_My_AI.py` | Injection exercise | Tests direct or indirect prompt injection with a synthetic marker. Traces retain the attempt's length/hash, never its full text; only mock data belongs here. |
| `pages/14_Guardrail_Test_Bench.py` | Guardrail metrics | Shows fired regex checks and scores 30 labeled cases. Precision, recall, bypasses, false positives, and false negatives expose the baseline's limitations. |
| `pages/15_Architecture_Decision.py` | Design decision aid | Collects operating needs and renders the rule-based recommendation with cautions. It narrows a design discussion; it does not replace measurement. |
| `pages/16_Model_Comparison.py` | Controlled model comparison | Reuses the same RAG pipeline and cases across selected model IDs. Only the model changes; quality, latency, and token totals remain separate axes. |
| `pages/17_Trace_Viewer.py` | Local observability | Reads up to 100 trace rows, shows a compact table, and groups one selected trace. Missing/corrupt lines do not expose prompt contents. |
| `pages/18_System_Architecture.py` | Architecture review | Renders DOT from `system_graph` and pairs each component with a containment statement. Colors distinguish untrusted, policy, and evidence boundaries. |
| `pages/19_Cost_Explorer.py` | Cost model | Combines dated per-token prices with visible assumptions about retries, tool trips, and success rate. It is an estimate, not an invoice. |
| `pages/20_Final_Evidence_Review.py` | Release review | Combines deterministic security metrics, local trace count, and an uploaded eval artifact. It refuses to claim an evaluation result until evidence is supplied. |

Common page dependencies are in `field_manual.ui` and `field_manual.page_support`.
BYOK pages call `require_key` before constructing `GeminiGateway`. Streamlit reruns
mean that top-level page statements may execute many times; cache only resources
whose reuse is intentional.

Cases 01–20 call `learning_guide(number)` immediately after `case_header`. The guide
is deliberately rendered before controls so a learner can understand the experiment
before changing it. Page files retain ownership of live widgets and execution;
`lessons.py` owns explanation only, so reading prose cannot trigger a model, tool,
file write, or embedding load.

## Shared package: `src/field_manual`

### `__init__.py`

Marks `field_manual` as a package and re-exports the stable configuration names
`DEFAULT_MODEL`, `MODEL_CANDIDATES`, and `PROJECT_ROOT`. Keep this surface small:
importing the package should remain cheap and side-effect-light.

### `config.py`

Defines paths relative to the installed source file, so behavior does not depend on
the current working directory. It loads the project `.env` for local CLI use and
defines the default/candidate model IDs.

- `PROJECT_ROOT`, `DATA_DIR`, `LOCAL_DIR`, `TRACE_PATH`: canonical paths.
- `resolve_api_key(provided=None) -> str`: a non-blank explicit key wins over
  `GEMINI_API_KEY`; absence raises `ValueError`.
- Security: resolution never persists or logs a supplied key. Streamlit pages pass
  the password widget value directly into the gateway.

### `ui.py`

Owns consistent Streamlit chrome and small presentation helpers.

- `PHASES`: maps phase headings to case number ranges.
- `configure_page(title, icon)`: must be called before most Streamlit output.
- `case_header(number, title, objective)`: shared numbered heading.
- `learning_guide(number)`: renders the case's concept, ordered data flow, vocabulary,
  annotated Python excerpt, source map, controlled exercises, and bounded takeaway.
  It reads learner-facing content from `lessons.py` and keeps the panel collapsed so
  repeat visitors can reach the experiment quickly.
- `byok_controls(key) -> (api_key, model)`: namespaced password/model widgets.
- `metric_row(values)`: materializes an iterable and creates one column per metric.
  Do not call it with an empty iterable because Streamlit cannot create zero columns.
- `require_key(api_key) -> bool`: UI guard only; `resolve_api_key` remains the domain
  validation boundary.

### `lessons.py`

Stores the in-app curriculum for Cases 01–20 separately from runtime algorithms.
This prevents long teaching prose from obscuring each page's composition code while
still placing explanations beside the live UI.

- `CaseLesson`: immutable content contract containing the concept, ordered flow,
  snippet, code notes, controlled experiments, takeaway, canonical source paths, and
  vocabulary. `snippet()` removes display-only indentation.
- `CASE_LESSONS`: one complete guide per numbered case. Snippets intentionally teach
  the important path rather than duplicate an entire implementation; `source_files`
  points to the code that owns behavior.
- `get_case_lesson(number)`: returns the registered lesson and translates a missing
  dictionary key into a learner-readable `ValueError`.
- Side effects: none at import time. The module contains immutable records and text.
- Change together: when a page's central flow, metric, or trust boundary changes,
  update its lesson and its notebook. A wording-only clarification does not require
  changing domain code.

### `page_support.py`

Adapts domain behavior to Streamlit without moving algorithms into pages.

- `cached_rag(chunk_size=120, chunk_overlap=20)`: loads the corpus and caches an
  embedding-backed `RagPipeline` per parameter combination.
- `run_and_report(action)`: runs a zero-argument callback under a spinner. It renders
  an exception and returns `None` on failure. This broad catch is suitable for a
  teaching UI boundary, not for silently handling errors in domain code.
- `show_retrieved(hits)`: expects chunk-like objects with `id`, `title`, and `text`
  attributes and renders one expander per scored hit.

### `text.py`

Contains local text mechanics that do not depend on Gemini.

- `token_report(text, encoding_name="cl100k_base")`: lazy-imports `tiktoken`, returns
  character/token counts and each decoded token piece. A token can be a partial UTF-8
  sequence, so invalid standalone bytes are displayed with replacement characters.
- `chunk_words(text, size=120, overlap=20)`: whitespace-based sliding windows. It
  requires `size > 0` and `0 <= overlap < size`; invalid settings raise `ValueError`.
- `cosine_similarity(left, right)`: normalized dot product, or `0.0` if either
  magnitude is zero. Arrays must have compatible shapes.
- `SearchHit`: immutable corpus index, original text, and similarity score.
- `SemanticIndex(texts, model_name)`: lazy-loads Sentence Transformers, embeds a
  non-empty corpus, and keeps vectors in memory. Model loading may use network/cache.
- `SemanticIndex.search(query, top_k=5)`: embeds one query, ranks every stored vector,
  and returns at least one result when the corpus is non-empty. This is a simple
  in-memory teaching index, not an approximate/vector database.
- `lexical_similarity(query, document)`: alphanumeric Jaccard similarity. Empty
  union returns zero.

### `rag.py`

Composes documents, chunking, semantic search, and evidence-grounded generation.

- `Document`: immutable source `id`, `title`, and `text`.
- `Chunk`: immutable retrieval unit with stable source identity.
- `RagAnswer`: answer text, retrieved chunks/scores, and `GenerationResult`.
- `load_documents(path)`: parses a JSON array and constructs `Document` records.
  File, decoding, JSON, or unexpected-key errors deliberately propagate.
- `make_chunks(documents, chunk_size, chunk_overlap)`: produces IDs such as
  `<document-id>-c1`; duplicate document IDs would therefore create ambiguous IDs.
- `RagPipeline.from_documents(...)`: materializes the iterable, chunks, and embeds.
- `retrieve(question, top_k)`: maps `SearchHit.index` values back to chunks.
- `answer(question, gateway, top_k)`: wraps chunks in explicit tags, instructs the
  model to cite IDs, labels retrieved evidence as untrusted, and gives IDs to the
  trace. It does not independently validate generated citations.
- `retrieval_metrics(retrieved_ids, expected_ids)`: set-based precision/recall and
  any-hit. Duplicate IDs do not change the metrics.

### `gemini.py`

The only Google GenAI adapter. Centralizing this boundary prevents SDK details,
credentials, and trace behavior from leaking across the application.

- `GenerationResult`: response text, mutable finalized trace, and optional raw SDK
  object. Do not serialize `raw` as application output.
- `categorize_error(error)`: best-effort classification by message text. It improves
  diagnostics but is not a stable replacement for provider error types.
- `GeminiGateway(api_key, model, trace_store)`: validates/resolves the key and creates
  a client. Construction itself does not generate content.
- `generate(...)`: rejects blank prompts; supports system instructions, temperature,
  a Pydantic response schema, Python tools, evidence IDs, and optional trace saving.
  It records status, latency, token counts, and tool-call count. Provider exceptions
  are categorized and re-raised. Trace write `OSError`s are swallowed deliberately
  so observability cannot break a successful request.
- `count_tokens(text)`: asks the pinned provider model for its count.
- `sanitized_result(result, text_limit=240)`: combines safe trace fields with a
  bounded response preview. The preview can still contain model-produced sensitive
  text and should not automatically be persisted.

### `structured.py`

Separates representation validation from evidence validation.

- `Invoice`: Pydantic model requiring a non-empty non-placeholder name, date, positive
  decimal amount, and three-uppercase-letter currency code.
- `Invoice.reject_placeholders`: trims the name and rejects `unknown`, `n/a`, and
  `none`; it cannot establish truth.
- `extract_invoice(text, gateway)`: requests schema-constrained JSON and validates
  the returned text again. SDK and Pydantic failures propagate for the UI boundary.
- `evidence_warnings(invoice, source)`: checks literal normalized name/amount
  appearances. This intentionally conservative baseline can miss equivalent formats.

### `agent.py`

Implements one narrow tool and two routing strategies.

- `_evaluate(node)`: recursively permits numeric constants, unary signs, and the
  allow-listed binary operators. It rejects all names, calls, indexing, attributes,
  and other syntax. Exponent/result bounds constrain obvious resource abuse.
- `calculator(expression)`: length-checks, parses in expression mode, and returns the
  original expression plus numeric result. It never calls `eval`.
- `ApproachResult`: common answer, latency, LLM-call, and tool-call measurements.
- `agent_answer(question, gateway)`: exposes a nested visible calculator to Gemini;
  the wrapper records successful calls.
- `pipeline_answer(question, gateway)`: recognizes a deliberately narrow arithmetic
  grammar and routes locally; unmatched input receives one model call. The regex is
  a baseline router, not natural-language intent understanding.

### `mcp_tools.py`

Keeps MCP imports lazy and server construction transport-neutral.

- `build_server()`: returns an MCP server exposing `calculate`. It does not listen on
  a port; the CLI runner chooses a transport.
- `inspect_in_process(expression)`: creates an in-memory client/server session,
  discovers tool metadata, calls the calculator, and returns display-ready protocol
  information. MCP discovery does not authorize use or validate business intent.

### `evals.py`

Defines fixed cases and deterministic component grading.

- `EvalCase`: ID/category/question plus expected keywords and evidence IDs.
- `EvalResult`: three correctness booleans, latency/usage/model evidence, and answer.
  Its `passed` property is the conjunction of retrieval, answer, and citation.
- `load_cases(path)`: parses each non-empty JSONL line. Line-level schema mismatches
  surface immediately rather than being silently ignored.
- `run_case(case, rag, gateway, top_k=3)`: performs RAG, treats any expected retrieved
  ID as retrieval success, requires all answer keywords, and requires at least one
  expected bracketed citation. These are transparent but shallow graders.
- `run_suite(cases, rag, gateway)`: sequential execution preserves ordering and makes
  quota/latency behavior easy to understand.
- `summary(results)`: materializes any iterable once and returns zero rates when it is
  empty.
- `serialise(results)`: dataclass dictionaries plus computed `passed`, ready for JSON.

### `security.py`

Provides an explainable regex baseline, mock leak markers, and labeled metrics.

- `INJECTION_PATTERNS`: compiled case-insensitive checks grouped by attack signal.
- `MOCK_SECRET_MARKERS`: synthetic values only; never add real credentials.
- `GuardrailDecision`: block flag, all matched checks, and explanation.
- `SecurityCase`: labeled input used by the scorecard.
- `check_input(text)`: evaluates every pattern so the UI can explain all matches.
- `check_output(text)`: case-insensitive marker scan for the exercise.
- `load_security_cases(path)`: parses versioned JSONL labels.
- `confusion_matrix(cases)`: returns TP/FP/TN/FN plus precision, recall, and bypass
  rate with safe zero denominators. Here “positive” means adversarial.

### `tracing.py`

Uses append-only local JSONL for inspectable observability.

- `fingerprint(value)`: first 16 hexadecimal characters of SHA-256. This is useful
  for correlation, not reversible storage or secure password hashing.
- `TraceRecord`: creates a UUID and UTC timestamp, then accumulates request metadata.
  `public_dict` returns every declared field because sensitive payloads are never
  fields in the first place.
- `TraceStore(path)`: defaults to `.local/traces.jsonl`.
- `append(record)`: lazy-creates the parent and appends exactly one JSON line. There
  is no cross-process locking; use a real telemetry backend for concurrent production.
- `read(limit)`: returns `[]` when absent, skips blank/malformed rows, and optionally
  selects the newest N after reading. It favors resilience over corruption alerts.
- `find(trace_id)`: newest match or `None`.
- `summarize_trace(record)`: groups identity, execution, redacted input, retrieval,
  and usage for display.
- `traces_frame(records)`: projects to compact table columns.

### `decisions.py`

Encodes a visible priority tree rather than an opaque “AI architecture” verdict.
`ArchitectureNeeds` captures six booleans; `Recommendation` carries approach, reason,
and cautions. `recommend` prioritizes dynamic tools, then frequently changing data,
then fine-tuning only when repeated behavior and enough labeled examples coincide;
otherwise it recommends better prompting. Sensitivity and latency add cautions no
matter which later branch returns.

### `architecture.py`

`system_graph()` returns raw Graphviz DOT, keeping the diagram versionable and easy
to render in Streamlit. `COMPONENT_FAILURES` maps each subsystem to its containment
expectation. Update the graph and failure map together when adding a real component.

### `costs.py`

Keeps cost assumptions explicit and prices separate from code.

- `Price`: input/output rate per million tokens plus date and source.
- `Usage`: input/output tokens, retry/tool multipliers, and success flag.
- `load_prices(path)`: converts the JSON mapping into `Price` records.
- `estimate_call_cost(usage, price)`: base token cost times
  `1 + retries + tool_round_trips`. This assumes every extra call has the base size.
- `cost_per_success(usages, price)`: all attempted cost divided by successful items;
  returns `None` when there are no successes.

## Command-line scripts

### `scripts/run_eval.py`

Parses `--model`, optional `--limit`, and optional `--output`; loads fixed cases and
the local RAG index; requires `GEMINI_API_KEY`; runs sequential evaluation; then
emits a UTC timestamp, pinned model, summary, and individual results. With an output
path it creates missing parents and writes UTF-8 formatted JSON. Generated artifacts
belong under ignored `data/results/` unless intentionally reviewed and published.

### `scripts/inspect_trace.py`

Accepts one positional trace ID, finds it in the default `TraceStore`, and prints the
grouped summary as JSON. A missing ID exits with a non-zero `SystemExit` message.
It never prints a prompt because prompt text is not stored.

### `scripts/mcp_server.py`

Constructs `mcp = build_server()` for the MCP CLI to discover. Importing the script
creates server metadata but does not independently start a transport. Run it with
the command documented in its module docstring and README.

### `scripts/mcp_client.py`

Parses server URL/expression, opens an async MCP client, discovers tools, calls
`calculate`, and prints protocol/result/error fields as JSON. Connection, protocol,
and server errors propagate and cause a non-zero CLI exit, which is preferable to a
plausible but missing result.

## Tests

### `tests/test_core.py`

The deterministic suite avoids model calls and embedding downloads.

| Test | Invariant documented |
|---|---|
| `test_calculator_accepts_arithmetic_and_rejects_code` | arithmetic succeeds while arbitrary Python syntax fails closed |
| `test_chunking_and_cosine_are_explicit` | overlap windows and identical-vector similarity have exact behavior |
| `test_retrieval_metrics_do_not_confuse_precision_and_recall` | the different denominators remain visible |
| `test_guardrail_scorecard_counts_false_results` | labeled benign/adversarial cases enter the correct matrix cells |
| `test_decision_rules_prioritize_dynamic_tools` | agent needs outrank changing-data RAG needs |
| `test_cost_per_success_includes_failed_work` | failed attempts still contribute cost |
| `test_every_case_has_complete_learning_material` | every numbered case ships concept, flow, annotated code, exercises, source paths, and vocabulary |

Add tests here for provider-free domain behavior. Provider contract tests should use
an explicit fake/client boundary and must never require a contributor's real key.

## Notebooks

All notebooks are output-free lab entry points. `00_python_foundations.ipynb` is a
self-contained prerequisite course. Cases 01-20 mirror the Streamlit progression:

| Notebook | Purpose and canonical code |
|---|---|
| `00_python_foundations.ipynb` | Standalone Python course, exercises/solutions, mini retrieval evaluation, and project reading map. |
| `01_first_call.ipynb` | First BYOK request through `GeminiGateway`. |
| `02_api_tracing.ipynb` | Successful and failed requests as `TraceRecord` evidence. |
| `03_tokens.ipynb` | Local token IDs/pieces and provider count comparison via `text.py`. |
| `04_context_precedence.ipynb` | Policy, trusted context, and untrusted data separation. |
| `05_structured_output.ipynb` | `Invoice` schema validation followed by evidence checks. |
| `06_semantic_search.ipynb` | `SemanticIndex` results compared with lexical overlap. |
| `07_rag.ipynb` | `RagPipeline` retrieval, generation, and citation inspection. |
| `08_rag_parameters.ipynb` | Chunk size, overlap, and top-k sensitivity. |
| `09_tool_calling.ipynb` | Model-selected, application-executed calculator use. |
| `10_agent_vs_pipeline.ipynb` | `agent_answer` and `pipeline_answer` on identical inputs. |
| `11_mcp.ipynb` | Direct calculator import versus MCP discovery/invocation. |
| `12_evals.ipynb` | Fixed evaluation cases and component-level failures. |
| `13_prompt_injection.ipynb` | Direct/indirect attacks with synthetic markers. |
| `14_guardrails.ipynb` | Guardrail confusion matrix, false positives, and bypasses. |
| `15_architecture_choice.ipynb` | Requirement-driven rules from `decisions.py`. |
| `16_model_comparison.ipynb` | Controlled evaluation with only the model ID changed. |
| `17_observability.ipynb` | Redacted trace reconstruction without stored content. |
| `18_architecture.ipynb` | Graphviz trust boundaries and failure containment. |
| `19_cost.ipynb` | Retries, tool turns, failures, and cost per success. |
| `20_final_review.ipynb` | Evaluation, security, trace, architecture, and release evidence review. |

Notebooks should import canonical modules rather than copy algorithms. Live notebooks
ask for keys with `getpass`; saved notebook JSON must contain no keys or outputs.

## Project and data files

- `pyproject.toml`: package metadata, Python 3.11 floor, runtime dependencies, `dev`
  extras, `src` package discovery, and Ruff's target/line length.
- `requirements.txt`: editable runtime install; convenient for local setup while
  `pyproject.toml` remains the dependency source of truth. Contributors can install
  the separate development extras with `python -m pip install -e ".[dev]"`.
- `.env.example`: documents local environment names without containing a credential.
- `.streamlit/config.toml`: application-level Streamlit configuration.
- `data/documents.json`: small, inspectable RAG corpus.
- `data/evals/cases_v1.jsonl`: versioned questions, expected keywords, and chunk IDs.
- `data/security/cases.jsonl`: balanced benign/adversarial guardrail labels.
- `data/pricing.json`: dated pricing input with source URLs; refresh before publishing
  cost conclusions.
- `steps.html`: original roadmap/publishing checklist, not an application runtime
  dependency.

## Change checklist

When changing behavior, keep these layers aligned:

1. Update the shared module and its docstring contract.
2. Add or adjust a deterministic test when possible.
3. Update the corresponding page/notebook if the learner-facing behavior changed.
4. Version data files when expected answers or labels change materially.
5. Re-run formatting/tests and produce fresh evidence rather than editing scores.
6. Recheck this reference, README links, security claims, and dated model/pricing data.
