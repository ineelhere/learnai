"""Case 05 UI: extract a validated invoice and surface unsupported-field warnings."""

import streamlit as st

from field_manual.gemini import GeminiGateway
from field_manual.page_support import run_and_report
from field_manual.structured import evidence_warnings, extract_invoice
from field_manual.ui import byok_controls, case_header, configure_page, learning_guide, require_key

configure_page("Case 05 · Structured Output", "🧾")
case_header(5, "Valid JSON. Wrong answer.", "Validate both the response schema and whether extracted facts are supported by source text.")
learning_guide(5)

api_key, model = byok_controls("case-05")
source = st.text_area("Messy invoice text", "Invoice for Acme Labs — issued 2026-09-01 — total due USD 1,249.50.", height=160)

if st.button("Extract and validate", type="primary") and require_key(api_key):
    output = run_and_report(lambda: extract_invoice(source, GeminiGateway(api_key, model)))
    if output:
        invoice, generation = output
        st.json(invoice.model_dump(mode="json"))
        warnings = evidence_warnings(invoice, source)
        if warnings:
            for warning in warnings:
                st.warning(warning)
        else:
            st.success("Schema-valid and basic source evidence checks passed.")
        st.caption(f"Trace {generation.trace.trace_id} · {generation.trace.latency_ms:.0f} ms")
