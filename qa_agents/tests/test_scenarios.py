"""Manual test scenarios (test-design/<target>/scenarios/*.json + .md): contract, sync with the .md twins, 1:1 with tests."""
import json
import tempfile
import unittest
from pathlib import Path

from qa_agents.core.models import Attachment, Failure, FailureKind, TestResult, TestStatus, TriageCategory, TriageDecision
from qa_agents.core.scenarios import find_by_title, validate
from qa_agents.core.settings import Settings
from qa_agents.cli.scenarios import problems_for
from qa_agents.tools.bug_tracker import FileBugTracker
from qa_agents.tools.evidence import EvidencePackager

settings = Settings.load()


class ScenarioCatalogTests(unittest.TestCase):
    def test_every_target_is_valid_in_sync_and_one_to_one_with_its_tests(self):
        for target in settings.targets:
            with self.subTest(target=target):
                self.assertEqual(problems_for(settings, target), [])

    def test_contract_rejects_incomplete_scenarios(self):
        doc = {"schemaVersion": "aqd-scenario/v1", "producer": "x", "generatedAt": "x", "target": "t",
               "scenario": {"id": "T-S01", "title": "t", "story": "s", "criterion": "c", "type": "maybe",
                            "priority": "P1", "tags": ["@regression"], "preconditions": ["p"], "expected": ["e"],
                            "steps": [{"id": 2, "intent": "do", "via": "", "expected": "ok"}]}}
        problems = " | ".join(validate(doc, "T-S01"))
        for expected in ("type must be one of", "step ids must be 1..n", "'via' is empty", "cleanup is required"):
            self.assertIn(expected, problems)


class BugCarriesScenarioTests(unittest.TestCase):
    def test_new_bug_gets_the_manual_steps_of_its_scenario(self):
        title = "INDIRIM10 coupon takes 10 percent off the subtotal"
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "trace.zip").write_bytes(b"zip")
            result = TestResult("purchase.spec.ts", title, TestStatus.FAILED,
                                Failure(FailureKind.VALUE_MISMATCH, "expected: 240, got: 120"),
                                attachments=(Attachment("trace", str(tmp / "trace.zip")),))
            tracker = FileBugTracker(tmp / "bugs.jsonl", "SHOP", EvidencePackager(tmp / "evidence"),
                                     lambda t: find_by_title(settings.paths.scenarios("shopdemo"), t))
            record, _ = tracker.report(result, TriageDecision(TriageCategory.PRODUCT_BUG, "wrong value", 0.9))

            self.assertEqual(record.scenario, "SHOP-S08-coupon-discount")
            folder = Path(record.evidence_dir)
            self.assertIn("| 2 | Apply coupon INDIRIM10", (folder / "scenario.md").read_text(encoding="utf-8"))
            self.assertEqual(json.loads((folder / "manifest.json").read_text())["scenario"], record.scenario)
