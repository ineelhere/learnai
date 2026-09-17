"""Case 19 UI: expose the cost effects of retries, tools, and success rate."""

import pandas as pd
import streamlit as st

from field_manual.costs import Usage, estimate_call_cost, load_prices
from field_manual.ui import case_header, configure_page, learning_guide, metric_row

configure_page("Case 19 · Cost Explorer", "💸")
case_header(19, "The cheapest system was not the one with the cheapest model.", "Compare sticker price per call with retries, tools, and cost per correct answer.")
learning_guide(19)

prices = load_prices()
model = st.selectbox("Model pricing snapshot", list(prices))
left, right = st.columns(2)
input_tokens = left.number_input("Input tokens / attempt", 1, 1_000_000, 1500)
output_tokens = right.number_input("Output tokens / attempt", 1, 100_000, 350)
retries = left.slider("Retries", 0, 5, 0)
tool_round_trips = right.slider("Additional tool round trips", 0, 5, 0)
success_rate = st.slider("Success rate", 0.05, 1.0, 0.8, 0.05)

price = prices[model]
usage = Usage(input_tokens, output_tokens, retries, tool_round_trips)
sticker = estimate_call_cost(Usage(input_tokens, output_tokens), price)
actual_attempt = estimate_call_cost(usage, price)
actual_success = actual_attempt / success_rate
metric_row([
    ("Sticker / call", f"${sticker:.6f}"),
    ("Actual / task", f"${actual_attempt:.6f}"),
    ("Cost / success", f"${actual_success:.6f}"),
])

st.dataframe(pd.DataFrame([
    {"component": "base generation", "multiplier": 1, "estimated_cost": sticker},
    {"component": "retries", "multiplier": retries, "estimated_cost": sticker * retries},
    {"component": "tool round trips", "multiplier": tool_round_trips, "estimated_cost": sticker * tool_round_trips},
]), use_container_width=True, hide_index=True)
st.caption(f"Illustrative standard pricing snapshot dated {price.as_of}. Re-check the linked provider price page before a real decision: {price.source}")
