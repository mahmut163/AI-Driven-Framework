"""Bug de-duplication, test history, workspace permissions and page registry consistency."""
import re
import tempfile
import unittest
from pathlib import Path

from qa_agents.core.locators import CSS, Locator
from qa_agents.core.models import Failure, FailureKind, TestResult, TestStatus, TriageCategory, TriageDecision
from qa_agents.core.settings import ROOT, Settings
from qa_agents.tools.bug_tracker import FileBugTracker
from qa_agents.tools.history import TestHistory
from qa_agents.tools.page_registry import PageRegistry
from qa_agents.tools.workspace import Workspace, WriteNotAllowed


def failed_result(title="t", locator="#x") -> TestResult:
    failure = Failure(FailureKind.ELEMENT_MISSING, "not found", Locator(CSS, locator))
    return TestResult("a.spec.ts", title, TestStatus.FAILED, failure)


class BugTrackerTests(unittest.TestCase):
    def test_same_root_cause_is_reported_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            tracker = FileBugTracker(Path(tmp) / "bugs.jsonl", "SHOP")
            decision = TriageDecision(TriageCategory.PRODUCT_BUG, "evidence", 0.8)
            first, created_first = tracker.report(failed_result(), decision)
            again, created_again = tracker.report(failed_result(), decision)
            other, created_other = tracker.report(failed_result(locator="#y"), decision)
        self.assertTrue(created_first)
        self.assertFalse(created_again)
        self.assertEqual(first.key, again.key)
        self.assertTrue(created_other)
        self.assertNotEqual(first.key, other.key)


class HistoryTests(unittest.TestCase):
    def test_keeps_only_last_entries_and_persists(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "history.json"
            history = TestHistory(path, max_entries=3)
            for status in (TestStatus.PASSED, TestStatus.FAILED, TestStatus.PASSED, TestStatus.FAILED):
                history.record([TestResult("a.spec.ts", "t", status)])
            self.assertEqual(TestHistory(path, 3).get("a.spec.ts::t"), ["failed", "passed", "failed"])


class WorkspaceTests(unittest.TestCase):
    def test_writes_outside_allowed_paths_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Workspace(Path(tmp) / "ws", Settings.load().paths.ui_tests)
            ws.reset()
            allowed = Settings.load().allowed_paths("generator", "shopdemo")
            with self.assertRaises(WriteNotAllowed):
                ws.write("ui-tests/shopdemo/pages/login.page.ts", "x", allowed)
            with self.assertRaises(WriteNotAllowed):
                ws.write("ui-tests/shopdemo/specs/../../../escape.ts", "x", allowed)    # inside the workspace but not allowed
            with self.assertRaises(WriteNotAllowed):
                ws.write("ui-tests/shopdemo/specs/../../../../escape.ts", "x", allowed)  # outside the workspace
            self.assertTrue(ws.write("ui-tests/shopdemo/specs/ok.spec.ts", "x", allowed).exists())


class PromotionTests(unittest.TestCase):
    def test_only_changed_files_in_promotable_folders_are_promoted(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            (repo / "ui-tests" / "t" / "pages").mkdir(parents=True)
            (repo / "ui-tests" / "t" / "pages" / "a.page.ts").write_text("eski")
            (repo / "ui-tests" / "t" / "pages" / "same.page.ts").write_text("same")
            ws = Workspace(Path(tmp) / "ws", repo / "ui-tests")
            ws.reset()
            ws.write("ui-tests/t/pages/a.page.ts", "yeni", ["ui-tests/t/pages/"])
            ws.write("ui-tests/t/specs/new.spec.ts", "test", ["ui-tests/t/specs/"])
            ws.write("ui-tests/t/data/x.ts", "forbidden folder", ["ui-tests/t/data/"])

            changed = ws.changed_files(["ui-tests/t/specs/", "ui-tests/t/pages/"])
            self.assertEqual(changed, ["ui-tests/t/specs/new.spec.ts", "ui-tests/t/pages/a.page.ts"])
            ws.promote(changed)
            self.assertEqual((repo / "ui-tests" / "t" / "pages" / "a.page.ts").read_text(), "yeni")
            self.assertTrue((repo / "ui-tests" / "t" / "specs" / "new.spec.ts").exists())
            self.assertFalse((repo / "ui-tests" / "t" / "data" / "x.ts").exists())


class TargetEnvironmentTests(unittest.TestCase):
    def test_environment_selects_url_and_unknown_environment_is_rejected(self):
        target = Settings.load().target("toolshop")
        self.assertEqual(target.url_for(None), target.base_url)
        self.assertEqual(target.url_for("with-bugs"), "https://with-bugs.practicesoftwaretesting.com")
        with self.assertRaises(ValueError):
            target.url_for("staging")


class PageRegistryConsistencyTests(unittest.TestCase):
    def test_every_target_registry_matches_its_fixtures_and_files(self):
        settings = Settings.load()
        for target in settings.targets:
            with self.subTest(target=target):
                registry = PageRegistry.load(settings.paths.page_registries, target)
                fixtures_ts = (settings.paths.ui_tests / target / "fixtures" / "index.ts").read_text(encoding="utf-8")
                declared = set(re.findall(r"^  (\w+): async \(\{ page \}", fixtures_ts, re.M))
                self.assertEqual(declared, set(registry.fixtures))
                for page in registry.all_specs:
                    self.assertTrue((ROOT / page.file).exists(), page.file)
                    self.assertIn(f"class {page.name} ", (ROOT / page.file).read_text(encoding="utf-8"))
                setups = list((settings.paths.ui_tests / target / "setup").glob("*.setup.ts"))
                # A shared session needs its setup; without one, a leftover setup would log in for nothing.
                self.assertEqual(bool(setups), settings.target(target).shared_session)
                self.assertTrue((settings.paths.ui_tests / target / "CONTEXT.md").exists())
                self.assertTrue(any(settings.paths.stories(target).glob("*.json")))


if __name__ == "__main__":
    unittest.main()
