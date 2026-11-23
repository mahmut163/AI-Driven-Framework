"""Safety rules of the explorer: what the browsing model may not do on a shared, real site, and the audit that
checks its history afterwards.

Three layers, from hard to soft:
  1. The browser only opens the allowed domains (browser-use `allowed_domains`): enforced by the library.
  2. The model gets no credentials, and the task tells it the rules (browse_prompt_v1.md).
  3. After the run, `audit()` reads what the model actually did. A violation fails the exploration and is shown at the
     top of the report, so a reviewer never builds on a run that broke the rules.

Layer 3 cannot undo an action; it makes it visible. That is why the screens offered to the explorer
(settings.json -> targets.<t>.explore.screens) are visitor screens without payment.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlparse

# Buttons whose click cannot be taken back on a shared site: orders, payments, messages to the shop.
IRREVERSIBLE = re.compile(r"\b(confirm|check payment|place order|pay( now)?|finish|send|submit order)\b", re.I)
# The shared demo accounts: a wrong password locks them for every visitor (3 attempts).
DEMO_ACCOUNT = re.compile(r"@practicesoftwaretesting\.com\b", re.I)


@dataclass(frozen=True)
class Step:
    """One action of the browsing model, normalised from browser-use's history."""
    action: str
    text: str = ""          # text the model typed, if any
    element: str = ""       # visible text / name of the element it acted on, if known
    url: str = ""


def host_allowed(url: str, allowed_domains: list[str]) -> bool:
    host = urlparse(url).hostname or ""
    if not host:
        return True  # about:blank, data: and the like
    return any(host == d or host.endswith(f".{d}") for d in allowed_domains)


def audit(steps: list[Step], visited: list[str], allowed_domains: list[str]) -> list[str]:
    """Rule violations in a finished exploration (empty list: none found)."""
    violations = [f"left the allowed domains: {url}" for url in visited if not host_allowed(url, allowed_domains)]
    for step in steps:
        if step.element and IRREVERSIBLE.search(step.element) and "click" in step.action.lower():
            violations.append(f"pressed an irreversible button: '{step.element}' ({step.action})")
        if DEMO_ACCOUNT.search(step.text):
            violations.append(f"typed a shared demo account: '{step.text}'")
    return violations
