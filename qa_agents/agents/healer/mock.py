"""Mock policy of the self-healing agent.

Deliberate weakness: picks the FIRST element with a similar name and ignores the visible text.
If a "Cancel" button comes before the "Sign in" button it picks the wrong one (eval: heal-003).
"""
from __future__ import annotations

import re

from qa_agents.core import dom
from qa_agents.core.locators import Locator


def _no_change(old: Locator, reason: str) -> dict:
    return {"changed_file": None, "old_locator": old.css, "new_locator": None,
            "new_source": None, "rationale": reason}


def respond(task: dict) -> dict:
    source: str = task["page_object_source"]
    old = Locator.from_css(task["broken_locator"])

    member_match = re.search(rf"readonly (\w+)\s*=\s*this\.page\.{re.escape(old.source)}", source)
    if not member_match:
        return _no_change(old, "Broken locator not found in the page object.")
    member = member_match.group(1)
    wants_button = re.search(r"button|btn", f"{member} {old.value}", re.I) is not None

    for el in dom.parse(task["dom_snapshot"]):
        candidate = dom.locator_of(el)
        if candidate is None or candidate == old:
            continue
        if wants_button and el.tag != "button":
            continue
        if candidate.similarity_to(old, el.tag) > 0:
            return {
                "changed_file": task["page_object_path"],
                "old_locator": old.css,
                "new_locator": candidate.css,
                "new_source": source.replace(f"this.page.{old.source}", f"this.page.{candidate.source}", 1),
                "rationale": f"{member}: replaced {old} with {candidate}.",
            }
    return _no_change(old, "No suitable element found; handed to a human.")
