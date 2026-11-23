"""Secret masking.

Every text written to disk (trace, bug record, report, evidence manifest) goes through here. Even if an
agent or an error message accidentally carries a token, password or cookie, it never leaks into files or CI
logs. TypeScript counterpart: test-support/shared/mask.ts (keep the patterns in both files identical).
"""
from __future__ import annotations

import re
from typing import Any

REDACTED = "***"

_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    # "Bearer <token>": keep the prefix, drop the token
    (re.compile(r"\b(Bearer\s+)[A-Za-z0-9._~+/=-]+", re.I), rf"\1{REDACTED}"),
    # key: value / key=value (keys that carry credentials)
    (re.compile(r"\b(password|passwd|pwd|token|secret|authorization|cookie|session|api[_-]?key)\b(\s*[:=]\s*)\S+",
                re.I), rf"\1\2{REDACTED}"),
    # Ham JWT
    (re.compile(r"\beyJ[A-Za-z0-9._-]{10,}"), REDACTED),
]


def mask(text: str) -> str:
    """Masks recognised secrets; ordinary text passes through unchanged."""
    if not isinstance(text, str) or not text:
        return text
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    return text


def mask_data(value: Any) -> Any:
    """Masks every string inside dicts/lists (for structures written as JSON)."""
    if isinstance(value, str):
        return mask(value)
    if isinstance(value, dict):
        return {k: mask_data(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [mask_data(v) for v in value]
    return value
