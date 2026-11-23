"""Rule-based first-pass classification: a failure is judged here first, then (if needed) by the triage agent.

Order matters: ENVIRONMENT -> TEST DATA -> LOCATOR -> APPLICATION BUG.
Environment and data problems look like "element not found" from the outside. With the wrong order,
self-heal fires while the site is down and healthy tests get "fixed". Therefore:

  - ENVIRONMENT and TEST DATA verdicts are final; the agent is not asked, no self-heal, no bug.
  - The agent may refine a verdict (e.g. locator -> product bug), but if the rule did not say LOCATOR
    it can never say "locator changed": only the rule opens the door to self-heal.
"""
from __future__ import annotations

import re

from qa_agents.core.models import Failure, FailureClass, FailureKind, TriageCategory, TriageDecision


# The site/browser itself is unreachable: nothing to do with the test code or the application logic.
_ENVIRONMENT = re.compile(
    r"net::ERR_|ECONNREFUSED|ECONNRESET|ENOTFOUND|EAI_AGAIN|socket hang up|getaddrinfo"
    r"|\b(?:502|503|504)\b.*(?:Bad Gateway|Service Unavailable|Gateway Time-?out)"
    r"|Target (?:page, context or browser|closed)|Browser has been closed|browserType\.launch"
    r"|Executable doesn't exist|webServer.*(?:exited|timed out)"
    r"|Navigation failed: HTTP \d{3}"  # BasePage.goto: the server answered with an error page (e.g. 404)
    r"|Test data setup failed: .* answered HTTP 5\d\d"  # the API used for set-up is down (test-support/<target>/api)
    r"|API did not answer:",  # requests to the API were unanswered when the test failed (ui-tests/shared/test-base.ts)
    re.I,
)
# The test collides with its own data, required data is missing, or a shared test account is unusable
# (e.g. locked by someone else on a public demo site): fix the data, not the code. No bug for the product.
_TEST_DATA = re.compile(
    r"\b409\b|already exists|duplicate (?:key|name|entry)"
    r"|account (?:is |has been )?locked|too many (?:failed )?(?:login )?attempts"
    r"|Test data setup failed",  # preparing data through the API failed: not the behaviour under test
    re.I,
)


def classify(failure: Failure | None) -> FailureClass:
    if failure is None:
        return FailureClass.UNKNOWN
    text = f"{failure.summary}\n{failure.raw}"
    if _ENVIRONMENT.search(text):
        return FailureClass.ENVIRONMENT
    if _TEST_DATA.search(text):
        return FailureClass.TEST_DATA
    if failure.kind is FailureKind.ELEMENT_MISSING:
        return FailureClass.LOCATOR
    if failure.kind is FailureKind.VALUE_MISMATCH:
        return FailureClass.APP_BUG
    return FailureClass.UNKNOWN


def needs_agent(rule: FailureClass) -> bool:
    """Environment and data verdicts are final; the triage agent refines the others."""
    return rule not in (FailureClass.ENVIRONMENT, FailureClass.TEST_DATA)


def guard(rule: FailureClass, decision: TriageDecision, min_confidence: float) -> TriageDecision:
    """Bounds the agent's verdict by the rule.

    1. If the rule did not say LOCATOR, the agent cannot say "locator changed" (no self-heal).
    2. A verdict below the confidence threshold is not applied; it goes to human review.
    """
    if decision.category is TriageCategory.LOCATOR_CHANGED and rule is not FailureClass.LOCATOR:
        fallback = TriageCategory.PRODUCT_BUG if rule is FailureClass.APP_BUG else TriageCategory.UNKNOWN
        return TriageDecision(fallback, f"[rule: {rule.value}] agent said locator, self-heal blocked. "
                                        f"{decision.evidence}", decision.confidence)
    if decision.confidence < min_confidence and decision.category is not TriageCategory.UNKNOWN:
        return TriageDecision(TriageCategory.UNKNOWN, f"[confidence {decision.confidence:.2f} < {min_confidence}] "
                                                      f"{decision.evidence}", decision.confidence)
    return decision
