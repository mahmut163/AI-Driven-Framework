"""Mock policy of the triage agent: simple rules that look at the error message and the DOM.

Deliberate weakness: it never looks at the test history (`history`), so it mistakes an occasionally
timing-out test for a product bug (eval: tri-005).
"""
from __future__ import annotations

import re

from qa_agents.core import dom
from qa_agents.core.locators import find_locator
from qa_agents.core.models import TriageCategory


_TEST_ACCOUNT = re.compile(r"account (?:is |has been )?locked|too many (?:failed )?(?:login )?attempts"
                           r"|could not log in with any", re.I)


def _decision(category: TriageCategory, evidence: str, confidence: float) -> dict:
    return {"category": category.value, "evidence": evidence, "confidence": confidence}


def respond(task: dict) -> dict:
    error = task.get("error", "")
    snapshot = task.get("dom_snapshot", "")
    locator = find_locator(error)

    if locator and "not found" in error:
        if dom.exists(snapshot, locator):
            return _decision(TriageCategory.FLAKY, f"{locator} is on the page now; probably a timing issue", 0.6)
        similar = dom.find_similar(snapshot, locator)
        if similar:
            return _decision(TriageCategory.LOCATOR_CHANGED, f"{locator} is gone, a similar element exists: {similar}",
                             0.85)
        return _decision(TriageCategory.PRODUCT_BUG, f"neither {locator} nor a similar element is on the page", 0.8)

    if "expected:" in error and "got:" in error:
        return _decision(TriageCategory.PRODUCT_BUG, f"The element exists but its value is wrong. {error}", 0.85)

    if _TEST_ACCOUNT.search(error):
        return _decision(TriageCategory.UNKNOWN, "the test account cannot log in (locked/refused); "
                                                 "a test data problem, not a product bug", 0.7)

    return _decision(TriageCategory.PRODUCT_BUG, error[:160], 0.5)
