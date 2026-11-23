import unittest

from qa_agents.core.locators import Locator
from qa_agents.core.quality_gates import check_generated_tests, check_heal_proposal

ALLOWED = ["ui-tests/specs/"]


def by_name(checks):
    return {c.name: c.passed for c in checks}


class GeneratedTestChecks(unittest.TestCase):
    def output(self, content, criteria=("k1",)):
        return {"files": [{"path": "ui-tests/specs/a.spec.ts", "content": content}],
                "coverage": [{"criterion": c, "test": c} for c in criteria]}

    def test_test_without_assertion_is_rejected(self):
        content = "test.describe('x', () => {\n  test('a', async () => {\n    // TODO\n  });\n});"
        self.assertFalse(by_name(check_generated_tests(["k1"], self.output(content), ALLOWED))["every test has an assertion"])

    def test_retrying_poll_assertion_counts_as_an_assertion(self):
        # Sorting checks compare the whole list with expect.poll(...); that is an assertion too.
        content = ("test.describe('x', () => {\n  test('a', async () => {\n"
                   "    await expect.poll(async () => isAscending(await names())).toBe(true);\n  });\n});")
        self.assertTrue(by_name(check_generated_tests(["k1"], self.output(content), ALLOWED))["every test has an assertion"])

    def test_before_each_is_not_counted_as_a_test(self):
        content = ("test.describe('x', () => {\n  test.beforeEach(async () => {\n    await open();\n  });\n"
                   "  test('a', async () => {\n    await expect(x).toBeVisible();\n  });\n});")
        self.assertTrue(all(c.passed for c in check_generated_tests(["k1"], self.output(content), ALLOWED)))

    def test_forbidden_patterns_and_uncovered_criteria(self):
        content = "test.describe('x', () => {\n  test.only('a', async () => {\n    await expect(x);\n  });\n});"
        checks = by_name(check_generated_tests(["k1", "k2"], self.output(content), ALLOWED))
        self.assertFalse(checks["every acceptance criterion is covered"])
        self.assertFalse(checks["no forbidden patterns (test.only, waitForTimeout, page.pause)"])


    def test_weak_or_unsafe_patterns_are_rejected(self):
        samples = [
            "await expect(page.locator('body')).toBeVisible();",
            "console.log('pw', process.env.PASSWORD);",
            "await (cartPage as any).checkout();",
            "await page.locator('//button[1]').click();",
        ]
        for line in samples:
            content = f"test.describe('x', () => {{\n  test('a', async () => {{\n    {line}\n    await expect(x).toBeVisible();\n  }});\n}});"
            with self.subTest(line=line):
                self.assertFalse(by_name(check_generated_tests(["k1"], self.output(content), ALLOWED))["no weak/unsafe patterns"])


class HealProposalChecks(unittest.TestCase):
    SOURCE = "a\n  readonly btn = this.page.locator('#old');\nb\n"
    DOM = '<button id="new">Kaydet</button>'

    def test_single_line_change_to_existing_element_passes(self):
        out = {"changed_file": "ui-tests/pages/x.ts", "old_locator": "#old", "new_locator": "#new",
               "new_source": self.SOURCE.replace("#old", "#new")}
        self.assertTrue(all(c.passed for c in check_heal_proposal(self.SOURCE, out, self.DOM, ["ui-tests/pages/"])))

    def test_new_locator_matching_several_elements_is_rejected(self):
        out = {"changed_file": "ui-tests/pages/x.ts", "old_locator": "#old", "new_locator": "#new",
               "new_source": self.SOURCE.replace("#old", "#new")}
        dom = self.DOM + '<a id="new">Kaydet</a>'
        checks = by_name(check_heal_proposal(self.SOURCE, out, dom, ["ui-tests/pages/"]))
        self.assertFalse(checks["new locator matches exactly one element"])

    def test_new_locator_must_be_visible_when_visibility_is_known(self):
        # Real run: instead of the invoice number, the hidden #house_number of the wizard's address step was proposed.
        out = {"changed_file": "ui-tests/pages/x.ts", "old_locator": "#old", "new_locator": "#new",
               "new_source": self.SOURCE.replace("#old", "#new")}
        name = "new locator points to a visible element"
        hidden = by_name(check_heal_proposal(self.SOURCE, out, self.DOM, ["ui-tests/pages/"], frozenset()))
        self.assertFalse(hidden[name])
        shown = by_name(check_heal_proposal(self.SOURCE, out, self.DOM, ["ui-tests/pages/"],
                                            frozenset({Locator.from_css("#new")})))
        self.assertTrue(shown[name])

    def test_multi_line_change_is_rejected(self):
        out = {"changed_file": "ui-tests/pages/x.ts", "old_locator": "#old", "new_locator": "#new",
               "new_source": self.SOURCE.replace("#old", "#new").replace("a\n", "x\n")}
        self.assertFalse(by_name(check_heal_proposal(self.SOURCE, out, self.DOM, ["ui-tests/pages/"]))["exactly one line changed"])


if __name__ == "__main__":
    unittest.main()


class HealKeepsElementKindTests(unittest.TestCase):
    """Real toolshop with-bugs case: the validation message 'email-error' was missing and the healer proposed the
    email INPUT (#email) because both names say "email". The assertion then compared a message with an empty input
    and a wrong bug was filed. A heal may change an element's name, never its kind."""

    SOURCE = "a\n  readonly emailError = this.page.getByTestId('email-error');\nb\n"
    DOM = '<form><input id="email" type="email"><div id="email-hint" class="error">x</div><button id="go">Go</button></form>'

    def proposal(self, new):
        return {"changed_file": "ui-tests/pages/x.ts", "old_locator": '[data-testid="email-error"]', "new_locator": new,
                "new_source": self.SOURCE.replace("getByTestId('email-error')", f"locator('{new}')")}

    def test_message_cannot_be_healed_to_an_input(self):
        checks = by_name(check_heal_proposal(self.SOURCE, self.proposal("#email"), self.DOM, ["ui-tests/pages/"]))
        self.assertFalse(checks["new locator is the same kind of element"])

    def test_tag_counts_as_kind_and_synonyms_match(self):
        self.assertTrue(Locator.from_css("#go").keeps_role_of(Locator.from_css("#login-btn"), "button"))
        self.assertTrue(Locator.from_css("#user-menu").keeps_role_of(Locator.from_css('[data-testid="nav-menu"]')))
        self.assertFalse(Locator.from_css("#email").keeps_role_of(Locator.from_css("#email-error"), "input"))
