import unittest

from qa_agents.core.locators import CSS, TEST_ID, Locator
from qa_agents.core.settings import Settings
from qa_agents.tools.runners.ts_parser import parse_page_object, parse_spec

settings = Settings.load()


class PageObjectParserTests(unittest.TestCase):
    def setUp(self):
        source = (settings.paths.ui_tests / "shopdemo" / "pages" / "login.page.ts").read_text(encoding="utf-8")
        self.model = parse_page_object(source)

    def test_fields_are_parsed_with_both_strategies(self):
        self.assertEqual(self.model.fields["loginButton"], Locator(CSS, "#login-btn"))
        self.assertEqual(self.model.fields["lockWarning"], Locator(TEST_ID, "account-locked"))

    def test_method_usage_is_resolved_transitively_in_order(self):
        self.assertEqual(self.model.locators_used_by("loginAs"),
                         [Locator(CSS, "#email"), Locator(CSS, "#password"), Locator(CSS, "#login-btn")])


class ComponentParserTests(unittest.TestCase):
    def test_component_members_resolve_through_page(self):
        ui = settings.paths.ui_tests / "shopdemo"
        page = parse_page_object((ui / "pages" / "product-detail.page.ts").read_text(encoding="utf-8"))
        header = parse_page_object((ui / "components" / "header.component.ts").read_text(encoding="utf-8"))
        library = {"HeaderComponent": header}
        self.assertEqual(page.components, {"header": "HeaderComponent"})
        self.assertEqual(page.locators_used_by("header", "cartCount", library), [Locator(TEST_ID, "cart-count")])
        self.assertEqual(page.locators_used_by("header", "openCart", library), [Locator(CSS, "#cart-link")])


class SpecParserTests(unittest.TestCase):
    SPEC = """import { test, expect } from '../fixtures';

test.describe('Sample', () => {
  test.beforeEach(async ({ loginPage }) => {
    await loginPage.open();
  });

  test('birinci', async ({ cartPage }) => {
    await expect(cartPage.total).toHaveText('1');
  });

  test('ikinci', async ({ cartPage }) => {
    for (let i = 0; i < 2; i++) {
      await cartPage.open();
    }
  });
});
"""

    TAGGED = """test.describe('Sample', { tag: '@regression' }, () => {
  test('kritik', { tag: '@smoke' }, async ({ cartPage }) => {
    await cartPage.open();
  });

  test('normal', async ({ cartPage }) => {
    await cartPage.open();
  });
});
"""

    def test_tags_combine_suite_and_test_level(self):
        tests = {t.title: t.tags for t in parse_spec(self.TAGGED)}
        self.assertEqual(tests["kritik"], {"@regression", "@smoke"})
        self.assertEqual(tests["normal"], {"@regression"})

    def test_top_level_setup_blocks_are_parsed(self):
        setup = """setup('oturum', { tag: ['@smoke', '@regression'] }, async ({ page, loginPage }) => {
  await loginPage.open();
});
"""
        [test] = parse_spec(setup)
        self.assertEqual((test.title, test.tags), ("oturum", {"@smoke", "@regression"}))

    def test_tests_include_before_each_body(self):
        tests = parse_spec(self.SPEC)
        self.assertEqual([t.title for t in tests], ["birinci", "ikinci"])
        self.assertTrue(all("loginPage.open()" in t.body for t in tests))
        self.assertIn("cartPage.open()", tests[1].body)


if __name__ == "__main__":
    unittest.main()


class WrappedTestDeclarationTests(unittest.TestCase):
    """Prettier wraps long test declarations over several lines; they must still be found (with their tags)."""

    SOURCE = """test.describe('Purchase', { tag: '@regression' }, () => {
  test('short title', async ({ page }) => {
    await expect(page).toHaveURL(/x/);
  });

  test(
    'a very long title that does not fit on one line together with its options',
    { tag: '@smoke' },
    async ({ productListPage }) => {
      await productListPage.open();
    },
  );
});
"""

    def test_both_forms_are_parsed_in_order(self):
        tests = parse_spec(self.SOURCE)
        self.assertEqual([t.title for t in tests],
                         ["short title", "a very long title that does not fit on one line together with its options"])
        self.assertIn("@smoke", tests[1].tags)
        self.assertIn("@regression", tests[1].tags)
        self.assertIn("productListPage.open()", tests[1].body)
