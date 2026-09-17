"""Observable, BYOK boundary around the Google GenAI client.

All generation passes through :class:`GeminiGateway`, which validates basic inputs,
creates redacted trace metadata, groups provider failures, and supports structured
output and function tools. Raw prompts and API keys are absent from saved traces.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Callable, Sequence

from pydantic import BaseModel

from .config import DEFAULT_MODEL, resolve_api_key
from .tracing import TraceRecord, TraceStore, fingerprint


@dataclass(slots=True)
class GenerationResult:
    """Model text paired with its trace and optional provider response object."""

    text: str
    trace: TraceRecord
    raw: Any = None


def categorize_error(error: Exception) -> str:
    """Map unstable provider messages to a small diagnostic category set."""
    message = str(error).lower()
    if any(word in message for word in ("api key", "unauth", "permission", "401", "403")):
        return "auth_error"
    if any(word in message for word in ("quota", "rate", "429", "resource_exhausted")):
        return "quota_error"
    if any(word in message for word in ("invalid", "malformed", "400")):
        return "invalid_request"
    if any(word in message for word in ("timeout", "deadline")):
        return "timeout"
    return error.__class__.__name__.lower()


class GeminiGateway:
    """Small observable boundary around the Google GenAI SDK.

    Construction creates a provider client but does not make a model request. A
    custom :class:`TraceStore` can be supplied for tests or alternate persistence.
    """

    def __init__(
        self,
        api_key: str,
        model: str = DEFAULT_MODEL,
        trace_store: TraceStore | None = None,
    ) -> None:
        """Create a gateway for one API key, pinned model, and trace destination."""
        from google import genai

        self.model = model
        self.client = genai.Client(api_key=resolve_api_key(api_key))
        self.trace_store = trace_store or TraceStore()

    def generate(
        self,
        prompt: str,
        *,
        system_instruction: str | None = None,
        temperature: float = 0.0,
        response_schema: type[BaseModel] | None = None,
        tools: Sequence[Callable[..., Any]] | None = None,
        retrieval_chunk_ids: Sequence[str] = (),
        save_trace: bool = True,
    ) -> GenerationResult:
        """Generate a response and record redacted execution metadata.

        Args:
            prompt: Non-empty user/application prompt sent to the provider.
            system_instruction: Optional higher-priority instruction.
            temperature: Sampling temperature passed to the SDK.
            response_schema: Optional Pydantic model for constrained JSON output.
            tools: Python callables exposed for automatic function calling.
            retrieval_chunk_ids: Safe evidence identifiers included in the prompt.
            save_trace: Whether to append the finalized trace to the trace store.

        Raises:
            ValueError: If ``prompt`` is blank.
            Exception: Provider errors are re-raised after the trace is finalized.

        Trace write failures are swallowed so an observability outage cannot turn a
        successful model response into an application failure.
        """
        from google.genai import types

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")
        trace = TraceRecord(
            model_id=self.model,
            prompt_length=len(prompt),
            prompt_hash=fingerprint(prompt),
            retrieval_chunk_ids=list(retrieval_chunk_ids),
        )
        config_kwargs: dict[str, Any] = {
            "temperature": temperature,
            "system_instruction": system_instruction,
        }
        if response_schema is not None:
            config_kwargs.update(
                response_mime_type="application/json",
                response_schema=response_schema,
            )
        if tools:
            config_kwargs["tools"] = list(tools)

        started = time.perf_counter()
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(**config_kwargs),
            )
            trace.status = "ok"
            usage = getattr(response, "usage_metadata", None)
            trace.input_tokens = int(getattr(usage, "prompt_token_count", 0) or 0)
            trace.output_tokens = int(getattr(usage, "candidates_token_count", 0) or 0)
            history = getattr(response, "automatic_function_calling_history", None) or []
            trace.tool_calls = sum(
                bool(getattr(part, "function_call", None))
                for item in history
                for part in getattr(item, "parts", [])
            )
            return GenerationResult(text=response.text or "", trace=trace, raw=response)
        except Exception as error:
            trace.status = "error"
            trace.error_type = categorize_error(error)
            raise
        finally:
            trace.latency_ms = round((time.perf_counter() - started) * 1000, 2)
            if save_trace:
                try:
                    self.trace_store.append(trace)
                except OSError:
                    # Observability must not turn a successful model response into an outage.
                    pass

    def count_tokens(self, text: str) -> int:
        """Return the provider token count for ``text`` using this gateway's model."""
        result = self.client.models.count_tokens(model=self.model, contents=text)
        return int(result.total_tokens or 0)


def sanitized_result(result: GenerationResult, text_limit: int = 240) -> dict[str, Any]:
    """Return trace metadata plus a bounded response preview for display."""
    return {**result.trace.public_dict(), "response_preview": result.text[:text_limit]}
