"""Central paths, model defaults, and API-key resolution for the application.

Paths are derived from this file rather than the process working directory, so the
CLI scripts and Streamlit pages can be launched from different locations.  Loading
``.env`` supports local development; visitor-supplied keys remain in memory.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
LOCAL_DIR = PROJECT_ROOT / ".local"
TRACE_PATH = LOCAL_DIR / "traces.jsonl"

load_dotenv(PROJECT_ROOT / ".env")

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
MODEL_CANDIDATES = (
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.5-flash-lite",
)


def resolve_api_key(provided: str | None = None) -> str:
    """Return a supplied key or the local environment key.

    Args:
        provided: An optional per-session key.  A non-empty value takes precedence
            over ``GEMINI_API_KEY``.

    Raises:
        ValueError: If neither source contains a non-blank key.

    The function only normalizes and returns the value; it never writes the key to
    disk, logs, or Streamlit state.
    """
    key = (provided or os.getenv("GEMINI_API_KEY", "")).strip()
    if not key:
        raise ValueError("A Gemini API key is required for this operation.")
    return key
