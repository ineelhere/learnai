"""Safe arithmetic tools and two orchestration strategies used in Cases 09-10.

The calculator deliberately accepts a tiny subset of Python's expression grammar.
The agent path lets Gemini choose that tool, while the pipeline path uses an explicit
regular-expression route.  Keeping both paths in one module makes their latency and
model/tool-call counts directly comparable.
"""

from __future__ import annotations

import ast
import math
import operator
import re
import time
from dataclasses import dataclass
from typing import Callable

from .gemini import GeminiGateway

_OPERATORS: dict[type[ast.operator], Callable[[float, float], float]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}


def _evaluate(node: ast.AST) -> float:
    """Recursively evaluate an allow-listed arithmetic AST node.

    Unsupported syntax and deliberately expensive numeric operations raise
    :class:`ValueError`.  No names, attribute access, indexing, or function calls
    reach Python's evaluator.
    """
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = _evaluate(node.operand)
        return value if isinstance(node.op, ast.UAdd) else -value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
        left, right = _evaluate(node.left), _evaluate(node.right)
        if isinstance(node.op, ast.Pow) and (abs(left) > 1_000_000 or abs(right) > 10):
            raise ValueError("Exponent is outside the safe calculation range.")
        result = _OPERATORS[type(node.op)](left, right)
        if not math.isfinite(result) or abs(result) > 1_000_000_000_000_000:
            raise ValueError("Result is outside the safe calculation range.")
        return result
    raise ValueError("Only numbers and +, -, *, /, %, and ** are allowed.")


def calculator(expression: str) -> dict[str, float | str]:
    """Calculate a numeric arithmetic expression without executing arbitrary Python."""
    if len(expression) > 120:
        raise ValueError("Expression is too long.")
    value = _evaluate(ast.parse(expression, mode="eval"))
    return {"expression": expression, "result": value}


@dataclass(slots=True)
class ApproachResult:
    """Observable outcome shared by the agent and deterministic pipeline paths."""

    answer: str
    latency_ms: float
    llm_calls: int
    tool_calls: int


def agent_answer(question: str, gateway: GeminiGateway) -> ApproachResult:
    """Ask the model to answer and optionally invoke the safe calculator.

    The nested wrapper records successful tool invocations without exposing mutable
    bookkeeping to the model-facing function schema.
    """
    calls: list[dict[str, float | str]] = []

    def visible_calculator(expression: str) -> dict[str, float | str]:
        """Calculate an arithmetic expression exactly. Use this for requested calculations."""
        result = calculator(expression)
        calls.append(result)
        return result

    started = time.perf_counter()
    result = gateway.generate(question, tools=[visible_calculator])
    return ApproachResult(
        result.text,
        round((time.perf_counter() - started) * 1000, 2),
        1,
        len(calls),
    )


def pipeline_answer(question: str, gateway: GeminiGateway) -> ApproachResult:
    """Route arithmetic locally and send all other questions to the model.

    This is intentionally a small deterministic baseline.  It reports zero LLM
    calls when the question matches the arithmetic grammar.
    """
    started = time.perf_counter()
    expression = re.fullmatch(r"\s*(?:what is|calculate|compute)?\s*([\d\s.+*/%()^-]+)\??\s*", question, re.I)
    if expression:
        value = calculator(expression.group(1).replace("^", "**"))
        return ApproachResult(
            f"{value['expression']} = {value['result']}",
            round((time.perf_counter() - started) * 1000, 2),
            0,
            1,
        )
    result = gateway.generate(question)
    return ApproachResult(
        result.text,
        round((time.perf_counter() - started) * 1000, 2),
        1,
        0,
    )
