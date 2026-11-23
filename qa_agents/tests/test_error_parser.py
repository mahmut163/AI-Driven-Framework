import unittest

from qa_agents.core.locators import CSS, TEST_ID, Locator
from qa_agents.core.models import FailureKind
from qa_agents.tools.runners.error_parser import parse_failure

# Samples taken from real Playwright output
VALUE_MISMATCH = """\x1b[31mError: expect(locator).toHaveText(expected) failed\x1b[39m

Locator:  getByTestId('discount')
Expected: "240 TL"
Received: "120 TL"
Timeout:  5000ms

Call log:
  - waiting for getByTestId('discount')
    14 × locator resolved to <span data-testid="discount">120 TL</span>
       - unexpected value "120 TL"
"""

ASSERTION_ELEMENT_MISSING = """Error: expect(locator).toBeVisible() failed

Locator: getByTestId('account-locked')
Expected: visible
Received: <element(s) not found>
Timeout: 5000ms
"""

# Newer Playwright wording (real toolshop with-bugs run): "Expected substring" / "Received string"
CONTAIN_TEXT_MISMATCH = """Error: expect(locator).toContainText(expected) failed

Locator: locator('tbody tr').filter({ has: getByTestId('product-title').getByText('Claw Hammer') })
Expected substring: "$34.44"
Received string:    "Claw Hammer$11.48$00.00"
Timeout: 10000ms
"""

# A plain value assertion without a locator (real toolshop with-bugs run)
PLAIN_VALUE_MISMATCH = """Error: expect(received).toContain(expected) // indexOf

Expected substring: "Claw Hammer"
Received string:    " Hammer "
"""

CLICK_TIMEOUT = """Error: locator.click: Timeout 5000ms exceeded.
Call log:
  - waiting for locator('#login-btn')
"""


class ErrorParserTests(unittest.TestCase):
    def test_value_mismatch(self):
        f = parse_failure(VALUE_MISMATCH)
        self.assertEqual(f.kind, FailureKind.VALUE_MISMATCH)
        self.assertEqual(f.locator, Locator(TEST_ID, "discount"))
        self.assertEqual((f.expected, f.actual), ('"240 TL"', '"120 TL"'))
        self.assertIn("expected", f.summary)

    def test_new_playwright_wording_is_a_value_mismatch(self):
        f = parse_failure(CONTAIN_TEXT_MISMATCH)
        self.assertEqual(f.kind, FailureKind.VALUE_MISMATCH)
        self.assertEqual((f.expected, f.actual), ('"$34.44"', '"Claw Hammer$11.48$00.00"'))

    def test_plain_value_assertion_is_a_value_mismatch_without_locator(self):
        f = parse_failure(PLAIN_VALUE_MISMATCH)
        self.assertEqual(f.kind, FailureKind.VALUE_MISMATCH)
        self.assertIsNone(f.locator)
        self.assertEqual(f.summary, 'Error: value expected: "Claw Hammer", got: " Hammer "')

    def test_missing_element_in_assertion(self):
        f = parse_failure(ASSERTION_ELEMENT_MISSING)
        self.assertEqual(f.kind, FailureKind.ELEMENT_MISSING)
        self.assertEqual(f.locator, Locator(TEST_ID, "account-locked"))

    def test_missing_element_on_click(self):
        f = parse_failure(CLICK_TIMEOUT)
        self.assertEqual(f.kind, FailureKind.ELEMENT_MISSING)
        self.assertEqual(f.locator, Locator(CSS, "#login-btn"))

    def test_test_timeout(self):
        f = parse_failure("Test timeout of 20000ms exceeded.")
        self.assertEqual(f.kind, FailureKind.TIMEOUT)

    def test_same_root_cause_has_same_signature(self):
        self.assertEqual(parse_failure(CLICK_TIMEOUT).signature,
                         parse_failure(CLICK_TIMEOUT.replace("5000ms", "7000ms")).signature)


if __name__ == "__main__":
    unittest.main()
