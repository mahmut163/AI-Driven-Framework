import base64
import json
import unittest

from qa_agents.core.models import FailureKind, TestStatus
from qa_agents.core import failure_rules
from qa_agents.core.models import FailureClass
from qa_agents.tools.runners.playwright_runner import (DOM_SNAPSHOT_ATTACHMENT, UNANSWERED_ANNOTATION,
                                                       parse_json_report)


def _report(dom_html: str) -> str:
    failed_run = {
        "error": {"message": "Error: expect(locator).toHaveText(expected) failed\n\n"
                             "Locator:  getByTestId('discount')\nExpected: \"240 TL\"\nReceived: \"120 TL\"\n"},
        "attachments": [{"name": DOM_SNAPSHOT_ATTACHMENT, "contentType": "text/html",
                         "body": base64.b64encode(dom_html.encode()).decode()}],
    }
    return json.dumps({"suites": [{"file": "purchase.spec.ts", "suites": [{"specs": [
        {"title": "kupon", "tests": [{"status": "unexpected", "results": [failed_run]}]},
        {"title": "liste", "tests": [{"status": "expected", "results": [{}]}]},
    ]}]}]})


class PlaywrightReportTests(unittest.TestCase):
    def test_failures_carry_parsed_error_and_dom_snapshot(self):
        html = '<span data-testid="discount">120 TL</span>'
        failed, passed = parse_json_report("Running 2 tests\n" + _report(html))
        self.assertEqual((failed.spec, failed.title, failed.status), ("purchase.spec.ts", "kupon", TestStatus.FAILED))
        self.assertEqual(failed.failure.kind, FailureKind.VALUE_MISMATCH)
        self.assertEqual(failed.dom_snapshot, html)
        self.assertEqual(passed.status, TestStatus.PASSED)
        self.assertIsNone(passed.dom_snapshot)

    def test_an_unanswered_api_request_turns_a_timeout_into_an_environment_failure(self):
        # Real toolshop case: the site's API hung; the test failed on "expected URL /auth/login" and looked like a bug.
        run = {"error": {"message": "Error: expect(page).toHaveURL(expected) failed\nExpected pattern: /\\/auth\\/login$/"},
               "annotations": [{"type": UNANSWERED_ANNOTATION, "description": "POST /users/register got no answer in 31 s"}]}
        report = json.dumps({"suites": [{"file": "e2e.spec.ts", "specs": [
            {"title": "journey", "tests": [{"status": "unexpected", "results": [run]}]}]}]})
        [result] = parse_json_report(report)
        self.assertIn("API did not answer: POST /users/register got no answer in 31 s", result.failure.raw)
        self.assertIs(failure_rules.classify(result.failure), FailureClass.ENVIRONMENT)


if __name__ == "__main__":
    unittest.main()
