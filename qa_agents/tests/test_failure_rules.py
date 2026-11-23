import unittest

from qa_agents.core import failure_rules
from qa_agents.core.locators import Locator
from qa_agents.core.models import Failure, FailureClass, FailureKind, TriageCategory, TriageDecision

LOCATOR = Locator.from_css("#checkout")


def failure(kind: FailureKind, summary: str, raw: str = "") -> Failure:
    return Failure(kind, summary, LOCATOR, raw=raw)


class ClassifyTests(unittest.TestCase):
    def test_environment_wins_over_locator_symptoms(self):
        # "element not found" also shows while the site is down; rule out the environment first.
        f = failure(FailureKind.ELEMENT_MISSING, "Error: #checkout not found",
                    "page.goto: net::ERR_CONNECTION_REFUSED at http://127.0.0.1:4173/")
        self.assertIs(failure_rules.classify(f), FailureClass.ENVIRONMENT)

    def test_gateway_errors_and_closed_browser_are_environment(self):
        for raw in ("Response 503 Service Unavailable", "Target page, context or browser has been closed"):
            self.assertIs(failure_rules.classify(failure(FailureKind.OTHER, raw, raw)), FailureClass.ENVIRONMENT)

    def test_error_page_on_navigation_is_environment(self):
        # Real toolshop with-bugs case: /auth/login answered 404, then "getByTestId('email') not found" looked
        # like a missing element and a product bug was filed.
        f = failure(FailureKind.OTHER, "Error: Navigation failed: HTTP 404 for https://example.com/auth/login",
                    "Error: Navigation failed: HTTP 404 for https://example.com/auth/login")
        self.assertIs(failure_rules.classify(f), FailureClass.ENVIRONMENT)

    def test_conflicting_data_is_test_data(self):
        f = failure(FailureKind.OTHER, "POST /users -> 409 Conflict: user already exists")
        self.assertIs(failure_rules.classify(f), FailureClass.TEST_DATA)

    def test_failed_api_set_up_is_test_data_or_environment_never_a_bug(self):
        # Data is prepared through the API (test-support/toolshop/api); its failure says nothing about the feature under test.
        rejected = "Error: Test data setup failed: POST users/register answered HTTP 422 (expected 201): {...}"
        self.assertIs(failure_rules.classify(failure(FailureKind.OTHER, rejected, rejected)), FailureClass.TEST_DATA)
        down = "Error: Test data setup failed: POST users/register answered HTTP 503 (expected 201): Service down"
        self.assertIs(failure_rules.classify(failure(FailureKind.OTHER, down, down)), FailureClass.ENVIRONMENT)

    def test_locked_shared_test_account_is_test_data_not_a_bug(self):
        # Real toolshop case: others locked the public demo account; a product bug was filed at 0.5 confidence.
        f = failure(FailureKind.OTHER, "Error: Could not log in with any demo account",
                    "customer@example.com: Account locked, too many failed attempts. Please contact the admin.")
        self.assertIs(failure_rules.classify(f), FailureClass.TEST_DATA)
        # The shop's own lock feature being missing is still judged as a locator/app problem.
        lock_test = failure(FailureKind.ELEMENT_MISSING, "Error: getByTestId('account-locked') not found",
                            "waiting for getByTestId('account-locked')")
        self.assertIs(failure_rules.classify(lock_test), FailureClass.LOCATOR)

    def test_missing_element_is_locator_and_wrong_value_is_app_bug(self):
        self.assertIs(failure_rules.classify(failure(FailureKind.ELEMENT_MISSING, "not found")), FailureClass.LOCATOR)
        self.assertIs(failure_rules.classify(failure(FailureKind.VALUE_MISMATCH, "expected: 240")),
                      FailureClass.APP_BUG)
        self.assertIs(failure_rules.classify(failure(FailureKind.TIMEOUT, "Test timeout")), FailureClass.UNKNOWN)

    def test_only_locator_bug_and_unknown_go_to_the_agent(self):
        self.assertFalse(failure_rules.needs_agent(FailureClass.ENVIRONMENT))
        self.assertFalse(failure_rules.needs_agent(FailureClass.TEST_DATA))
        self.assertTrue(failure_rules.needs_agent(FailureClass.LOCATOR))


class GuardTests(unittest.TestCase):
    def test_agent_cannot_open_self_heal_when_rule_did_not_say_locator(self):
        decision = TriageDecision(TriageCategory.LOCATOR_CHANGED, "the selector may have changed", 0.95)
        guarded = failure_rules.guard(FailureClass.APP_BUG, decision, 0.5)
        self.assertIs(guarded.category, TriageCategory.PRODUCT_BUG)
        guarded = failure_rules.guard(FailureClass.UNKNOWN, decision, 0.5)
        self.assertIs(guarded.category, TriageCategory.UNKNOWN)

    def test_agent_may_refine_a_locator_rule(self):
        for category in (TriageCategory.LOCATOR_CHANGED, TriageCategory.PRODUCT_BUG, TriageCategory.FLAKY):
            decision = TriageDecision(category, "", 0.9)
            self.assertIs(failure_rules.guard(FailureClass.LOCATOR, decision, 0.5).category, category)

    def test_low_confidence_goes_to_human(self):
        decision = TriageDecision(TriageCategory.PRODUCT_BUG, "not sure", 0.3)
        self.assertIs(failure_rules.guard(FailureClass.APP_BUG, decision, 0.5).category, TriageCategory.UNKNOWN)


if __name__ == "__main__":
    unittest.main()
