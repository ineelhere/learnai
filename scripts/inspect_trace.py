"""CLI for finding one local trace and printing its grouped, redacted summary.

Usage: ``python scripts/inspect_trace.py TRACE_ID``.
"""

from __future__ import annotations

import argparse
import json

from field_manual.tracing import TraceStore, summarize_trace


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Inspect a redacted request trace.")
    parser.add_argument("trace_id")
    args = parser.parse_args()
    record = TraceStore().find(args.trace_id)
    if record is None:
        raise SystemExit(f"Trace not found: {args.trace_id}")
    print(json.dumps(summarize_trace(record), indent=2))
