"""Case 00 UI: teach the Python subset needed to understand and extend this project.

The lesson is deliberately project-shaped: every language feature is connected to a
real module or pattern used later in The Field Manual. Code blocks are explanatory
and do not execute user input.
"""

import streamlit as st

from field_manual.ui import configure_page

configure_page("Python Foundations", "🐍")

st.title("Starter · Python Foundations for This Project")
st.write(
    "A focused Python course for reading, changing, and testing the Field Manual. "
    "You do not need to master all of Python first; you need a dependable mental "
    "model for the features this codebase actually uses."
)
st.info(
    "Companion lab: `notebooks/00_python_foundations.ipynb`. It is output-free, "
    "self-contained, and compatible with Google Colab."
)
st.link_button(
    "Open this lesson in Google Colab",
    "https://colab.research.google.com/github/ineelhere/learnai/blob/main/"
    "notebooks/00_python_foundations.ipynb",
)

st.subheader("What 'ready' means")
st.markdown(
    """
By the end, you should be able to:

- trace values through a function and explain its return type;
- choose a list, tuple, set, or dictionary deliberately;
- read comprehensions, generators, dataclasses, and Pydantic models;
- handle expected failures without hiding programming errors;
- load JSON/JSONL safely with `pathlib` and UTF-8;
- understand imports, package boundaries, callbacks, and `async`/`await`;
- write a focused `pytest` assertion; and
- recognize where untrusted data crosses a security boundary.

Suggested order: **Core Python → Functions and types → Data models → Files and
errors → Project patterns → Testing and safety**. Then begin Case 01.
"""
)

core, functions, models, io_errors, project, testing = st.tabs(
    [
        "1 · Core Python",
        "2 · Functions & types",
        "3 · Data models",
        "4 · Files & errors",
        "5 · Project patterns",
        "6 · Testing & safety",
    ]
)

with core:
    st.header("Values, names, and control flow")
    st.markdown(
        """
Python names point to objects. Assignment does not copy a mutable object; it gives
the same object another name. This matters when a list of chunks or results is
passed between functions.
"""
    )
    st.code(
        """model = "gemini-example"
top_k = 3
temperature = 0.0
enabled = True
error_type = None

original = ["doc-1"]
alias = original          # both names refer to one list
copy = list(original)     # a new list
alias.append("doc-2")
assert original == ["doc-1", "doc-2"]
assert copy == ["doc-1"]""",
        language="python",
    )
    st.markdown(
        """
The project relies on four collection types:

| Type | Best use | Project example |
|---|---|---|
| `list[T]` | ordered, changeable sequence | retrieved chunks and eval results |
| `tuple[T, ...]` | fixed, ordered values | model choices and secret markers |
| `set[T]` | unique values and set algebra | expected vs. retrieved chunk IDs |
| `dict[K, V]` | key-to-value lookup | JSON payloads and metric summaries |

Strings, tuples, integers, and frozen dataclasses are immutable. Lists and
dictionaries are mutable. Prefer returning a new value unless mutation is part of a
class's clear responsibility, as it is for a trace record during one request.
"""
    )
    st.code(
        """scores = {"retrieval": 0.8, "answer": 0.7}

for name, score in scores.items():
    if score >= 0.75:
        print(f"{name}: pass")
    else:
        print(f"{name}: investigate")

passing = [name for name, score in scores.items() if score >= 0.75]
unique_ids = {"doc-1", "doc-1", "doc-2"}  # duplicates collapse""",
        language="python",
    )
    st.markdown(
        """
Comprehensions read as: **expression, for each item, optionally if condition**.
They are excellent for a short transformation. Use a normal loop when steps need
names, logging, multiple branches, or explanation.

Truthiness is common in the codebase: empty strings/collections and `None` are
false; non-empty values are true. Use `is None` when absence is meaningfully
different from zero or an empty collection.
"""
    )

with functions:
    st.header("Functions are contracts")
    st.markdown(
        """
A good function has a narrow job, explicit inputs, a predictable return value, and
a documented failure mode. Type hints describe that contract for humans and tools;
Python does not enforce most hints at runtime.
"""
    )
    st.code(
        '''def retrieval_metrics(
    retrieved_ids: list[str],
    expected_ids: list[str],
) -> dict[str, float]:
    """Calculate simple set-based retrieval scores."""
    retrieved = set(retrieved_ids)
    expected = set(expected_ids)
    matches = retrieved & expected
    return {
        "precision": len(matches) / len(retrieved) if retrieved else 0.0,
        "recall": len(matches) / len(expected) if expected else 0.0,
    }''',
        language="python",
    )
    st.markdown(
        """
Read `str | None` as “a string or no value,” `Sequence[str]` as “any ordered string
sequence,” and `Callable[[], T]` as “a zero-argument function returning some type
`T`.” A leading `*` in a signature makes every following argument keyword-only,
which prevents ambiguous calls as an API grows.
"""
    )
    st.code(
        """from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")

def run_and_report(action: Callable[[], T]) -> T | None:
    try:
        return action()     # call the function that was passed in
    except ValueError:
        return None

# A lambda delays work until run_and_report calls it.
result = run_and_report(lambda: int("3"))""",
        language="python",
    )
    st.warning(
        "The real UI helper catches broad exceptions so a teaching page remains "
        "usable. In domain code, catch only exceptions you can meaningfully handle."
    )
    st.markdown(
        """
Imports also communicate architecture. `from .config import DATA_DIR` is a relative
import inside the package. `from field_manual.rag import RagPipeline` is an absolute
package import used by pages and scripts. Imports normally run a module's top-level
code once, so reusable modules should define behavior—not launch servers or make API
requests during import.
"""
    )

with models:
    st.header("Dataclasses and validated models")
    st.markdown(
        """
Use a dataclass for structured internal data. `frozen=True` prevents field
reassignment; `slots=True` catches accidental attributes and reduces overhead.
Neither option validates external input by itself.
"""
    )
    st.code(
        '''from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Document:
    id: str
    title: str
    text: str

document = Document(id="rag-1", title="RAG", text="Retrieve first.")
print(document.title)''',
        language="python",
    )
    st.markdown(
        """
Use Pydantic at an untrusted boundary, such as model-generated JSON. It parses and
validates runtime data, can constrain fields, and produces a JSON schema that a
model API can use for structured output.
"""
    )
    st.code(
        '''from decimal import Decimal
from pydantic import BaseModel, Field

class Invoice(BaseModel):
    name: str = Field(min_length=1)
    amount: Decimal = Field(gt=0)
    currency: str = Field(pattern=r"^[A-Z]{3}$")

invoice = Invoice.model_validate(
    {"name": "Ada Labs", "amount": "42.50", "currency": "USD"}
)''',
        language="python",
    )
    st.markdown(
        """
Validation proves that data has the right shape—not that a model's claim is true.
That is why `structured.py` separately checks whether extracted values appear in
the source. Schema validity and evidence grounding are different tests.

Properties expose computed information with attribute syntax. For example,
`EvalResult.passed` combines three stored booleans without storing a fourth value
that could drift out of sync.
"""
    )

with io_errors:
    st.header("Paths, JSON, and expected failure")
    st.code(
        '''import json
from pathlib import Path

path = Path("data") / "documents.json"
raw = json.loads(path.read_text(encoding="utf-8"))

# JSON Lines stores one independent JSON value per line.
rows = [
    json.loads(line)
    for line in Path("cases.jsonl").read_text(encoding="utf-8").splitlines()
    if line
]''',
        language="python",
    )
    st.markdown(
        """
`pathlib.Path` is portable and composable. Specify UTF-8 so behavior does not depend
on the operating system. JSON supports objects, arrays, strings, numbers, booleans,
and null; it does not preserve Python classes automatically. JSONL is convenient
for append-only traces and versioned cases because each line is independent.

Exceptions separate a normal return path from a failure path. Raise `ValueError`
when a value violates a function's contract. Catch narrowly where you can recover,
add context, or translate the error for a user. A `finally` block runs whether the
operation succeeds or fails, which is why the gateway finalizes latency there.
"""
    )
    st.code(
        '''started = time.perf_counter()
try:
    response = provider.generate(prompt)
except ProviderTimeout as error:
    trace.status = "error"
    trace.error_type = "timeout"
    raise                     # preserve the original failure
finally:
    trace.latency_ms = (time.perf_counter() - started) * 1000''',
        language="python",
    )
    st.markdown(
        """
Use `with path.open(...) as handle` for resources that must close. The context
manager performs cleanup even after an exception. Never put API keys, raw prompts,
or sensitive retrieved text into logs merely because JSON makes it easy.
"""
    )

with project:
    st.header("Patterns used by this application")
    st.subheader("Streamlit reruns")
    st.markdown(
        """
Streamlit executes a page from top to bottom after an interaction. Widgets return
the current value; conditionals decide what appears. `st.session_state` preserves
per-session values between reruns, while `st.cache_resource` reuses expensive
resources such as an embedding model. Cached objects must be safe to share in the
scope Streamlit gives them.
"""
    )
    st.code(
        '''question = st.text_input("Question")
if st.button("Run") and question.strip():
    result = answer(question)
    st.session_state["last-result"] = result

if "last-result" in st.session_state:
    st.write(st.session_state["last-result"])''',
        language="python",
    )
    st.subheader("Classes and dependency boundaries")
    st.markdown(
        """
`GeminiGateway` owns provider-specific work; `RagPipeline` owns retrieval; pages own
presentation. Passing a gateway into a function is dependency injection: the
function declares what collaborator it needs instead of constructing hidden global
state. This makes alternatives and tests easier.

Class methods receive `cls` and are useful as named constructors. Instance methods
receive `self` and operate on one object's state. A leading underscore, such as
`_evaluate`, marks an implementation detail by convention.
"""
    )
    st.subheader("Async I/O")
    st.code(
        '''import asyncio
from mcp import Client

async def inspect_server(url: str) -> list[str]:
    async with Client(url) as client:
        tools = await client.list_tools()
        return [tool.name for tool in tools.tools]

# A synchronous CLI creates the event loop at its boundary.
names = asyncio.run(inspect_server("http://localhost:8000/mcp"))''',
        language="python",
    )
    st.markdown(
        """
`async def` returns a coroutine. `await` pauses that coroutine while I/O can make
progress; it does not make CPU-heavy work faster. Keep one clear sync/async boundary
and do not call `asyncio.run` from inside an event loop.
"""
    )

with testing:
    st.header("Tests, invariants, and secure parsing")
    st.markdown(
        """
A useful test names one behavior, arranges a small input, calls the code, and asserts
observable output. Test boundary conditions and failure behavior, not private lines
of implementation.
"""
    )
    st.code(
        '''import pytest

def test_chunking_rejects_full_overlap() -> None:
    with pytest.raises(ValueError):
        chunk_words("one two", size=2, overlap=2)

def test_retrieval_metric_keeps_precision_and_recall_distinct() -> None:
    result = retrieval_metrics(["a", "b"], ["b", "c", "d"])
    assert result["precision_at_k"] == 1 / 2
    assert result["recall_at_k"] == 1 / 3''',
        language="python",
    )
    st.markdown(
        """
Never use `eval()` on user input. The calculator parses text into an abstract syntax
tree (AST), then recursively accepts only numeric constants and specific arithmetic
operators. Everything else fails closed. Parsing creates structure; an allow-list
decides which structure is safe.
"""
    )
    st.code(
        '''tree = ast.parse(expression, mode="eval")

if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
    return float(node.value)
if isinstance(node, ast.BinOp) and type(node.op) in ALLOWED_OPERATORS:
    return ALLOWED_OPERATORS[type(node.op)](visit(node.left), visit(node.right))
raise ValueError("Unsupported expression")''',
        language="python",
    )
    st.subheader("Practice before Case 01")
    st.markdown(
        """
1. Write `mean_latency(records)` so an empty list returns `None`.
2. Load `data/documents.json` and build a dictionary keyed by document ID.
3. Create a frozen `Experiment` dataclass with model, top-k, and notes fields.
4. Write a test proving `chunk_words` rejects negative overlap.
5. Explain why a valid `Invoice` can still contain an unsupported claim.
6. Trace the direct and model-backed branches of `pipeline_answer` on paper.
"""
    )
    with st.expander("Check your reasoning"):
        st.markdown(
            """
- Guard against division by zero before calculating the mean.
- A dictionary comprehension can use `{item["id"]: item for item in rows}`.
- `frozen=True, slots=True` matches other immutable project records.
- Use `pytest.raises(ValueError)` around the exact call.
- Schema validation checks type/shape; evidence checking tests source support.
- Arithmetic takes the local calculator branch; unmatched text uses one LLM call.
"""
        )

with st.expander("Project reading route · turn syntax into codebase understanding"):
    st.markdown(
        """
Read the repository in this order after completing the exercises:

1. `src/field_manual/text.py` — pure functions, a dataclass, validation, and one index class.
2. `src/field_manual/rag.py` — how documents, chunks, retrieval, and generation compose.
3. `src/field_manual/tracing.py` — defaults, mutable request state, hashing, and JSONL I/O.
4. `src/field_manual/gemini.py` — dependency boundaries and `try`/`except`/`finally`.
5. `src/field_manual/evals.py` — iterable processing, properties, and deterministic grading.
6. `src/field_manual/agent.py` — callbacks, closures, regular expressions, and safe AST recursion.
7. `src/field_manual/lessons.py` — immutable curriculum records used to drive repeated UI.
8. Any `pages/*.py` file — top-to-bottom Streamlit composition with reusable domain code.
9. `tests/test_core.py` — executable examples of the behaviors that must remain true.

Keep `docs/code_reference.md` open while reading. For every function, ask: **What
enters? What returns? What can fail? What state or external system can it change?**
"""
    )

st.divider()
st.success(
    "Next: work through the Colab notebook, then open Case 01. Return here whenever "
    "a later module uses a Python construct you do not yet recognize."
)
