"""Screen inventory comparison (no browser): what counts as added, removed, changed and untested."""
import tempfile
import unittest
from pathlib import Path

from qa_agents.core.inventory import TestIdIndex, compare, report


def screen(*items: dict) -> dict:
    return {"schemaVersion": "aqd-inventory/v1", "screen": "payment", "items": list(items)}


HOLDER = {"key": "field:card_holder_name", "kind": "field", "testId": "card_holder_name", "type": "text",
          "label": "Card Holder Name"}
METHOD = {"key": "field:payment-method", "kind": "field", "testId": "payment-method", "type": "select-one",
          "options": ["Bank Transfer", "Cash on Delivery"]}


class CompareTests(unittest.TestCase):
    def test_same_screen_has_no_differences(self):
        diff = compare(screen(HOLDER, METHOD), screen(HOLDER, METHOD), "payment")
        self.assertFalse(diff.has_changes)

    def test_a_new_option_is_a_change_of_the_list(self):
        more = {**METHOD, "options": [*METHOD["options"], "Crypto"]}
        diff = compare(screen(METHOD), screen(more), "payment")
        self.assertEqual(len(diff.changed), 1)
        self.assertIn("Crypto", report("toolshop", [diff]))

    def test_new_and_missing_elements(self):
        diff = compare(screen(HOLDER), screen(METHOD), "payment")
        self.assertEqual([i["key"] for i in diff.added], ["field:payment-method"])
        self.assertEqual([i["key"] for i in diff.removed], ["field:card_holder_name"])

    def test_buttons_without_a_name_are_reported(self):
        eye = {"key": "button:unnamed button.btn", "kind": "button", "unnamed": True}
        diff = compare(screen(HOLDER, eye), screen(HOLDER, eye), "login")
        self.assertEqual(diff.unnamed, ["button:unnamed button.btn"])
        self.assertIn("buttons without text or name", report("toolshop", [diff]))

    def test_without_baseline_or_capture(self):
        self.assertTrue(compare(None, screen(HOLDER), "payment").no_baseline)
        self.assertTrue(compare(screen(HOLDER), None, "payment").not_captured)


class TestIdIndexTests(unittest.TestCase):
    def index(self, code: str) -> TestIdIndex:
        folder = Path(tempfile.mkdtemp())
        (folder / "page.ts").write_text(code, encoding="utf-8")
        return TestIdIndex([folder / "page.ts"])

    def test_quoted_ids_and_prefix_patterns_count(self):
        index = self.index("""
            readonly holder = this.page.getByTestId('card_holder_name');
            readonly cards = this.page.locator('a[data-test^="product-"]');
            option(id: string) { return this.page.getByTestId(`option-${id}`); }
        """)
        self.assertTrue(index.covers("card_holder_name"))
        self.assertTrue(index.covers("product-01ABC"))
        self.assertTrue(index.covers("option-3"))
        self.assertFalse(index.covers("cvv"))

    def test_untested_ids_are_listed(self):
        index = self.index("getByTestId('card_holder_name')")
        diff = compare(screen(HOLDER, METHOD), screen(HOLDER, METHOD), "payment", index)
        self.assertEqual(diff.untested, ["payment-method"])
        self.assertFalse(diff.has_changes, "untested ids are a hint, not a difference")


if __name__ == "__main__":
    unittest.main()
