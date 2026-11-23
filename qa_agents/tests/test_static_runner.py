"""Mock generator + static runner together: everything passes on v1, known issues are caught on v2."""
import tempfile
import unittest
from pathlib import Path

from qa_agents.agents.generator import mock as generator_mock
from qa_agents.core.locators import CSS, Locator
from qa_agents.core.models import Story
from qa_agents.core.settings import Settings
from qa_agents.tools.page_registry import PageRegistry
from qa_agents.tools.runners.static_runner import StaticRunner
from qa_agents.tools.workspace import Workspace

settings = Settings.load()


class StaticRunnerTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.workspace = Workspace(Path(self._tmp.name), settings.paths.ui_tests)
        self.workspace.reset()
        for story in Story.load_all(settings.paths.stories("shopdemo"), "shopdemo").values():
            for file in generator_mock.respond(story.to_task())["files"]:
                self.workspace.write(file["path"], file["content"], settings.allowed_paths("generator", "shopdemo"))
        registry = PageRegistry.load(settings.paths.page_registries, "shopdemo")
        self.runner = StaticRunner(self.workspace, registry, settings.target("shopdemo"))

    def tearDown(self):
        self._tmp.cleanup()

    def test_all_tests_pass_against_v1(self):
        results = self.runner.run("v1")
        self.assertEqual(len(results), 10)  # 1 session setup + 4 login + 5 purchase
        self.assertEqual([r.title for r in results if r.failed], [])

    def test_v2_renamed_buttons_are_found(self):
        failures = {r.title: r.failure.locator for r in self.runner.run("v2") if r.failed}
        self.assertEqual(failures["standard user session is prepared"], Locator(CSS, "#login-btn"))
        self.assertEqual(failures["product is added to the cart and the cart counter updates"], Locator(CSS, "#add-to-cart"))
        # Tests that seed the cart directly do not depend on the add-to-cart button
        self.assertNotIn("INDIRIM10 coupon takes 10 percent off the subtotal", failures)

    def test_tag_filter_runs_only_smoke_tests_and_setup(self):
        registry = PageRegistry.load(settings.paths.page_registries, "shopdemo")
        smoke = StaticRunner(self.workspace, registry, settings.target("shopdemo"), tag="smoke").run("v1")
        self.assertEqual(len(smoke), 4)  # session setup + 3 critical-path tests


class StaticRunnerRemoteTargetTests(unittest.TestCase):
    def test_static_runner_refuses_remote_targets(self):
        from qa_agents.tools.runners.base import RunnerError
        registry = PageRegistry.load(settings.paths.page_registries, "toolshop")
        with self.assertRaises(RunnerError):
            StaticRunner(Workspace(Path(tempfile.gettempdir()), settings.paths.ui_tests), registry,
                         settings.target("toolshop"))


if __name__ == "__main__":
    unittest.main()
