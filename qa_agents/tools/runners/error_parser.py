"""Turns Playwright's long error messages into a typed `Failure`."""
from __future__ import annotations

import re

from qa_agents.core.locators import find_locator
from qa_agents.core.models import Failure, FailureKind

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
_EXPECTED_RE = re.compile(r"^Expected(?: string| substring| pattern| value)?:\s*(.+)$", re.M)
_RECEIVED_RE = re.compile(r"^Received(?: string| value)?:\s*(.+)$", re.M)
# A plain value assertion (no locator): expect(received).toContain(expected), expect(x).toBe(y), ...
_VALUE_ASSERTION_RE = re.compile(r"expect\(received\)\.\w+")
_ELEMENT_NOT_FOUND = "element(s) not found"


def strip_ansi(text: str) -> str:
    return _ANSI_RE.sub("", text or "")


def parse_failure(raw_message: str) -> Failure:
    msg = strip_ansi(raw_message).strip()
    locator = find_locator(msg)
    expected = _EXPECTED_RE.search(msg)
    received = _RECEIVED_RE.search(msg)

    # Element found but its value differs: e.g. expected "240 TL", got "120 TL"
    if locator and expected and received and _ELEMENT_NOT_FOUND not in received.group(1):
        exp, act = expected.group(1).strip(), received.group(1).strip()
        return Failure(FailureKind.VALUE_MISMATCH, f"Error: {locator} expected: {exp}, got: {act}",
                       locator, exp, act, msg)

    # A computed value is wrong (no element involved): e.g. a search result name that does not match the term
    if not locator and expected and received and _VALUE_ASSERTION_RE.search(msg):
        exp, act = expected.group(1).strip(), received.group(1).strip()
        return Failure(FailureKind.VALUE_MISMATCH, f"Error: value expected: {exp}, got: {act}", None, exp, act, msg)

    # Element never found: "<element(s) not found>" in an assertion, or a timeout on click
    waited_in_vain = "waiting for" in msg and re.search(r"[Tt]imeout", msg) and "resolved to" not in msg
    if locator and (_ELEMENT_NOT_FOUND in msg or waited_in_vain):
        return Failure(FailureKind.ELEMENT_MISSING, f"Error: {locator} not found", locator, raw=msg)

    first_line = msg.splitlines()[0] if msg else "Unknown error"
    kind = FailureKind.TIMEOUT if first_line.startswith("Test timeout") else FailureKind.OTHER
    return Failure(kind, first_line, locator, raw=msg)
