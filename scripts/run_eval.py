"""CLI runner that produces a dated, model-pinned RAG evaluation artifact.

The command requires ``GEMINI_API_KEY``. With ``--output`` it creates parent
directories and writes formatted JSON; otherwise it writes the same payload to
standard output. No benchmark score is bundled or fabricated by the repository.
"""

from __future__ import annotations

import argparse
import json
import os
from datetime import UTC, datetime

from field_manual.evals import load_cases, run_suite, serialise, summary
from field_manual.gemini import GeminiGateway
from field_manual.rag import RagPipeline, load_documents


def main() -> None:
    """Parse CLI options, run the selected cases, and emit the result payload."""
    parser = argparse.ArgumentParser(description="Run the versioned RAG evaluation suite.")
    parser.add_argument("--model", default=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"))
    parser.add_argument("--limit", type=int)
    parser.add_argument("--output")
    args = parser.parse_args()

    cases = load_cases()
    if args.limit:
        cases = cases[: args.limit]
    rag = RagPipeline.from_documents(load_documents())
    results = run_suite(cases, rag, GeminiGateway(os.environ["GEMINI_API_KEY"], args.model))
    payload = {
        "created_at": datetime.now(UTC).isoformat(),
        "model": args.model,
        "summary": summary(results),
        "results": serialise(results),
    }
    rendered = json.dumps(payload, indent=2)
    if args.output:
        from pathlib import Path

        path = Path(args.output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
