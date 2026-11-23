import unittest

from qa_agents.core import dom
from qa_agents.core.locators import CSS, TEST_ID, Locator, find_locator


class LocatorTests(unittest.TestCase):
    def test_from_css_recognizes_test_id_selector(self):
        self.assertEqual(Locator.from_css('[data-testid="total"]'), Locator(TEST_ID, "total"))
        self.assertEqual(Locator.from_css("#login-btn"), Locator(CSS, "#login-btn"))

    def test_source_and_css_round_trip(self):
        loc = Locator(TEST_ID, "discount")
        self.assertEqual(loc.source, "getByTestId('discount')")
        self.assertEqual(Locator.from_css(loc.css), loc)

    def test_find_locator_in_playwright_messages(self):
        self.assertEqual(find_locator("waiting for locator('#add-to-cart')"), Locator(CSS, "#add-to-cart"))
        self.assertEqual(find_locator("Locator: getByTestId('account-locked')"), Locator(TEST_ID, "account-locked"))
        self.assertIsNone(find_locator("Test timeout of 30000ms exceeded."))

    def test_name_tokens(self):
        self.assertEqual(Locator(CSS, "#add-to-cart").name_tokens, {"add", "to", "cart"})


class DomTests(unittest.TestCase):
    HTML = """
      <form id="login-form">
        <button id="signin-btn">Giriş yap</button>
        <a id="forgot-btn" href="/forgot/">Şifremi unuttum</a>
      </form>
      <script>rows.innerHTML = `<tr data-testid="cart-item"></tr>`;
              document.querySelector('[data-testid="account-locked"]');</script>
    """

    def test_exists_for_static_elements(self):
        self.assertTrue(dom.exists(self.HTML, Locator(CSS, "#signin-btn")))
        self.assertFalse(dom.exists(self.HTML, Locator(CSS, "#login-btn")))

    def test_exists_counts_elements_rendered_from_js_templates(self):
        self.assertTrue(dom.exists(self.HTML, Locator(TEST_ID, "cart-item")))

    def test_exists_ignores_selectors_inside_js_code(self):
        self.assertFalse(dom.exists(self.HTML, Locator(TEST_ID, "account-locked")))

    def test_find_similar_skips_containers_and_prefers_best_overlap(self):
        similar = dom.find_similar(self.HTML, Locator(CSS, "#login-btn"))
        self.assertIn(similar, {Locator(CSS, "#signin-btn"), Locator(CSS, "#forgot-btn")})
        self.assertNotEqual(similar, Locator(CSS, "#login-form"))
        self.assertEqual(dom.find_similar(self.HTML, Locator(CSS, "#add-to-basket-x")), None)


if __name__ == "__main__":
    unittest.main()
