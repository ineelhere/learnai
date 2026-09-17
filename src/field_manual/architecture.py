"""Architecture diagram source and failure-containment notes for Case 18."""

from __future__ import annotations


def system_graph() -> str:
    """Return Graphviz DOT describing data flow and trust boundaries."""
    return r'''
digraph FieldManual {
  rankdir=LR;
  graph [bgcolor="transparent", fontname="Arial"];
  node [shape=box, style="rounded,filled", fillcolor="#12161c", color="#586373", fontcolor="#e6edf3", fontname="Arial"];
  edge [color="#8b96a5", fontcolor="#8b96a5", fontname="Arial"];

  visitor [label="Visitor\nUNTRUSTED INPUT", color="#e5484d"];
  ui [label="Streamlit UI\nBYOK session"];
  guard [label="Input/output\nguardrails", color="#e5b93f"];
  orchestrator [label="Orchestration\ncontext + policy"];
  retrieval [label="Local retrieval\npublic corpus"];
  gemini [label="Gemini API\nexternal boundary", color="#c297ff"];
  tools [label="Validated tools\nleast privilege"];
  evals [label="Versioned evals\nregression gate", color="#2dd4bf"];
  traces [label="Redacted traces\nmetadata only", color="#2dd4bf"];

  visitor -> ui [label="prompt + key"];
  ui -> guard [label="text only"];
  guard -> orchestrator [label="allowed input"];
  orchestrator -> retrieval [label="query"];
  retrieval -> orchestrator [label="chunk IDs + text"];
  orchestrator -> gemini [label="prompt + BYOK"];
  orchestrator -> tools [label="validated args"];
  tools -> orchestrator [label="structured result"];
  orchestrator -> guard [label="candidate output"];
  orchestrator -> traces [label="hashes, IDs, latency"];
  evals -> orchestrator [label="fixed cases"];
}
'''


COMPONENT_FAILURES = {
    "Streamlit UI": "A UI failure affects one session; keys remain memory-only.",
    "Guardrails": "Fail closed for known policy checks, but retain a human-readable reason.",
    "Orchestration": "Owns timeouts, retries, and the evidence-only answer policy.",
    "Retrieval": "No hits produces an explicit insufficient-evidence response.",
    "Gemini API": "Provider errors are categorized; retries are bounded and observable.",
    "Tools": "Arguments are validated before a narrow function is called.",
    "Evals": "A failed regression blocks a release; it does not mutate production data.",
    "Traces": "Prompt text is never stored, limiting disclosure if logs leak.",
}
