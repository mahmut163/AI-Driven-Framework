"""Explorer agent: safety audit, the browser-use wiring (with a stand-in library) and the mock end to end."""
import json
import os
import sys
import types
import unittest
from unittest import mock

from qa_agents.agents.explorer import browser
from qa_agents.agents.explorer.guard import Step, audit, host_allowed
from qa_agents.cli import explore
from qa_agents.core.settings import Settings

ALLOWED = ["practicesoftwaretesting.com"]


class GuardTests(unittest.TestCase):
    def test_subdomains_of_an_allowed_domain_are_allowed(self):
        self.assertTrue(host_allowed("https://api.practicesoftwaretesting.com/products", ALLOWED))
        self.assertFalse(host_allowed("https://practicesoftwaretesting.com.attacker.test/", ALLOWED))

    def test_a_clean_run_has_no_violations(self):
        steps = [Step("click_element_by_index", element="Add to cart"), Step("input_text", text="no-such-user@example.com")]
        self.assertEqual(audit(steps, ["https://practicesoftwaretesting.com/"], ALLOWED), [])

    def test_irreversible_clicks_demo_accounts_and_other_sites_are_violations(self):
        steps = [Step("click_element_by_index", element="Confirm"),
                 Step("input_text", text="customer@practicesoftwaretesting.com")]
        violations = audit(steps, ["https://example.org/"], ALLOWED)
        self.assertEqual(len(violations), 3, violations)


class FakeHistory:
    def __init__(self, answer: str):
        self._answer = answer

    def final_result(self):
        return self._answer

    def urls(self):
        return ["https://practicesoftwaretesting.com/auth/register", "https://example.org/"]

    def model_actions(self):
        element = types.SimpleNamespace(node_text="Register", attributes={})
        return [{"click_element_by_index": {"index": 7}, "interacted_element": element},
                {"input_text": {"index": 3, "text": "a@b.test"}, "interacted_element": None}]


def fake_browser_use(answer: str, calls: dict) -> types.ModuleType:
    """Stands in for the browser-use package: records how it is called, answers like it."""
    module = types.ModuleType("browser_use")

    class Browser:
        def __init__(self, **kwargs):
            calls["browser"] = kwargs

        async def kill(self):
            calls["closed"] = True

    class ChatAnthropic:
        def __init__(self, model):
            calls["model"] = model

    class Agent:
        def __init__(self, **kwargs):
            calls["agent"] = kwargs

        async def run(self, max_steps):
            calls["max_steps"] = max_steps
            return FakeHistory(answer)

    module.Browser, module.ChatAnthropic, module.Agent = Browser, ChatAnthropic, Agent
    return module


class BrowseTests(unittest.TestCase):
    ANSWER = "Done. " + json.dumps({"screen": "register", "visited": [], "observations": [], "issues": []})

    def test_browse_wires_the_library_and_audits_the_history(self):
        calls: dict = {}
        with mock.patch.dict(sys.modules, {"browser_use": fake_browser_use(self.ANSWER, calls)}), \
                mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}):
            result = browser.browse(task="explore", start_url="https://practicesoftwaretesting.com/auth/register",
                                    allowed_domains=ALLOWED, model="claude-sonnet-5-5", max_steps=12, headless=True)
        self.assertEqual(calls["browser"], {"headless": True, "allowed_domains": ALLOWED})
        self.assertEqual(calls["model"], "claude-sonnet-5-5")
        self.assertEqual(calls["max_steps"], 12)
        self.assertTrue(calls["closed"], "the browser is closed after the run")
        self.assertEqual(result.report["screen"], "register")
        self.assertEqual([s.action for s in result.steps], ["click_element_by_index", "input_text"])
        self.assertEqual(result.violations, ["left the allowed domains: https://example.org/"])

    def test_without_key_or_library_it_says_what_is_missing(self):
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": ""}):
            with self.assertRaisesRegex(browser.ExplorationError, "ANTHROPIC_API_KEY"):
                browser.browse(task="", start_url="", allowed_domains=ALLOWED, model="m", max_steps=1, headless=True)
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "k"}), mock.patch.dict(sys.modules, {"browser_use": None}):
            with self.assertRaisesRegex(browser.ExplorationError, "requirements-explorer.txt"):
                browser.browse(task="", start_url="", allowed_domains=ALLOWED, model="m", max_steps=1, headless=True)

    def test_the_task_carries_the_rules_the_goal_and_the_inventory(self):
        task = browser.render_task(base_url="https://x.test", screen="login", start_url="https://x.test/auth/login",
                                   goal="validation", inventory=[{"key": "field:email", "kind": "field", "label": "Email"}],
                                   allowed_domains=ALLOWED)
        for text in ("Never log in", "practicesoftwaretesting.com", "validation", "field: Email", '"issues"'):
            self.assertIn(text, task)


class MockExplorationTests(unittest.TestCase):
    def test_mock_mode_explores_without_browser_and_writes_the_report(self):
        settings = Settings.load()
        report, violations = explore.explore(settings, "toolshop", "register")
        self.assertEqual(violations, [])
        self.assertEqual(report["llm_mode"], "mock")
        analysis = report["analysis"]
        self.assertTrue(analysis["suspected_bugs"], "the unnamed eye button is reported")
        self.assertTrue((settings.paths.exploration / "toolshop" / "register.md").exists())

    def test_known_bugs_are_read_from_the_test_support_file(self):
        bugs = explore.known_bugs(Settings.load(), "toolshop")
        self.assertTrue(any("CART-S18" in bug for bug in bugs), bugs)


if __name__ == "__main__":
    unittest.main()
