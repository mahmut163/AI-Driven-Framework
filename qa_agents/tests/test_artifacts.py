import base64
import json
import tempfile
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from qa_agents.core.mask import mask, mask_data
from qa_agents.core.models import (Attachment, Failure, FailureKind, TestResult, TestStatus, TriageCategory,
                         TriageDecision)
from qa_agents.core.settings import Settings
from qa_agents.cli import metrics, precheck
from qa_agents.tools.bug_tracker import FileBugTracker
from qa_agents.tools.evidence import EvidencePackager
from qa_agents.core.locators import Locator
from qa_agents.tools.runners.playwright_runner import FINDING_ANNOTATION, VISIBLE_ELEMENTS_ATTACHMENT, parse_json_report

JWT = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjMifQ.abc123"


class MaskTests(unittest.TestCase):
    def test_credentials_are_redacted_and_plain_text_is_untouched(self):
        text = f"Authorization: Bearer {JWT} password=hunter2 cookie: sid=42 toplam 240 TL"
        masked = mask(text)
        for secret in (JWT, "hunter2", "sid=42"):
            self.assertNotIn(secret, masked)
        self.assertIn("toplam 240 TL", masked)

    def test_nested_structures_are_masked(self):
        self.assertEqual(mask_data({"a": ["token=x1"], "n": 3}), {"a": ["token=***"], "n": 3})


class EvidenceTests(unittest.TestCase):
    def test_bug_gets_an_evidence_folder_with_masked_files_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "trace.zip").write_bytes(b"PK..")
            (tmp / "error-context.md").write_text(f"header Bearer {JWT}", encoding="utf-8")
            result = TestResult("purchase.spec.ts", "coupon", TestStatus.FAILED,
                                Failure(FailureKind.VALUE_MISMATCH, "expected: 240, got: 120"),
                                attachments=(Attachment("trace", str(tmp / "trace.zip")),
                                             Attachment("error-context", str(tmp / "error-context.md")),
                                             Attachment("video", str(tmp / "missing.webm"))))
            tracker = FileBugTracker(tmp / "bugs.jsonl", "SHOP", EvidencePackager(tmp / "evidence"))
            record, created = tracker.report(result, TriageDecision(TriageCategory.PRODUCT_BUG, "wrong value", 0.9))

            folder = Path(record.evidence_dir)
            self.assertTrue(created)
            self.assertEqual(folder.name, "SHOP-101")
            manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["schemaVersion"], "aqd-evidence/v1")
            self.assertEqual(sorted(manifest["files"]), ["error-context.md", "trace.zip"])  # a missing file is skipped
            self.assertNotIn(JWT, (folder / "error-context.md").read_text(encoding="utf-8"))


class RunnerParsingTests(unittest.TestCase):
    def test_failed_test_keeps_file_attachments_and_findings(self):
        report = {"suites": [{"file": "purchase.spec.ts", "specs": [{"title": "kupon", "tests": [{
            "status": "unexpected", "projectName": "chromium",
            "annotations": [{"type": FINDING_ANNOTATION, "description": "HTTP 500: GET /api/cart"},
                            {"type": "issue", "description": "SHOP-7"}],
            "results": [{"error": {"message": "Error: boom"},
                         "attachments": [{"name": "trace", "path": "/x/trace.zip", "contentType": "application/zip"},
                                         {"name": "dom-snapshot", "body": "PGh0bWw+"}]}],
        }]}]}]}
        visible = [{"id": "order-confirmation"}, {"testId": "finish"}]
        report["suites"][0]["specs"][0]["tests"][0]["results"][0]["attachments"].append(
            {"name": VISIBLE_ELEMENTS_ATTACHMENT, "body": base64.b64encode(json.dumps(visible).encode()).decode()})
        [result] = parse_json_report(json.dumps(report))
        self.assertEqual(result.attachments, (Attachment("trace", "/x/trace.zip", "application/zip"),))
        self.assertEqual(result.visible_locators,
                         frozenset({Locator.from_css("#order-confirmation"), Locator.from_css('[data-testid="finish"]')}))
        self.assertEqual(result.findings, ("HTTP 500: GET /api/cart",))


class MetricsTests(unittest.TestCase):
    @staticmethod
    def _run(run_id: str, outcomes: dict[str, str]) -> dict:
        return {"runId": run_id, "durationMs": 1000, "tests": [
            {"id": f"chromium|a.spec.ts|{t}", "title": t, "project": "chromium", "file": "a.spec.ts",
             "outcome": o, "attempts": [{"status": "passed", "ms": 100}], "findings": []}
            for t, o in outcomes.items()]}

    def test_flaky_and_always_failing_tests_are_detected(self):
        runs = [self._run("1", {"stable": "expected", "wobbly": "expected", "broken": "unexpected"}),
                self._run("2", {"stable": "expected", "wobbly": "unexpected", "broken": "unexpected"}),
                self._run("3", {"stable": "expected", "wobbly": "flaky", "broken": "unexpected"})]
        m = metrics.compute(runs)
        self.assertEqual([r["test"] for r in m["flaky"]], ["wobbly"])
        self.assertEqual([r["test"] for r in m["alwaysFailing"]], ["broken"])
        self.assertEqual(m["trend"][1]["passRate"], round(1 / 3, 3))
        self.assertIn("Flaky tests", metrics.to_markdown("shopdemo", m))

    def test_pipeline_rounds_are_excluded_by_default(self):
        # Self-heal changes code between pipeline rounds; those rounds must not distort flaky detection.
        with tempfile.TemporaryDirectory() as tmp:
            for name, source in (("1", "direct"), ("2", "pipeline"), ("3", "direct")):
                run = {**self._run(name, {"t": "expected"}), "source": source}
                (Path(tmp) / f"{name}.json").write_text(json.dumps(run), encoding="utf-8")
            self.assertEqual([r["runId"] for r in metrics.load_runs(Path(tmp), 10)], ["1", "3"])
            self.assertEqual(len(metrics.load_runs(Path(tmp), 10, include_pipeline=True)), 3)


class PrecheckTests(unittest.TestCase):
    def test_ready_when_app_answers_and_not_ready_when_down(self):
        target = Settings.load().target("shopdemo")
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "login").mkdir()
            (Path(tmp) / "login" / "index.html").write_text('<button data-testid="login-button">', encoding="utf-8")
            server = ThreadingHTTPServer(("127.0.0.1", 0), partial(_QuietHandler, directory=tmp))
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                url = f"http://127.0.0.1:{server.server_port}"
                self.assertTrue(all(c.passed for c in precheck.run_checks(target, url, 5)))
            finally:
                server.shutdown()
                server.server_close()
            down = precheck.run_checks(target, url, 2)
            self.assertFalse(down[0].passed)

    def test_blocked_by_bot_protection_is_not_reported_as_down(self):
        # Protection such as Cloudflare answers scripts with 403; the site is up, so tests must not be stopped.
        target = Settings.load().target("shopdemo")
        for code, ready in ((403, True), (429, True), (503, False)):
            server = ThreadingHTTPServer(("127.0.0.1", 0), partial(_StatusHandler, code))
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                [check] = precheck.run_checks(target, f"http://127.0.0.1:{server.server_port}", 5)
                self.assertIs(check.passed, ready, code)
            finally:
                server.shutdown()
                server.server_close()


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


class _StatusHandler(SimpleHTTPRequestHandler):
    def __init__(self, status, *args, **kwargs):
        self._status = status
        super().__init__(*args, **kwargs)

    def do_GET(self):
        self.send_response(self._status)
        self.end_headers()

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    unittest.main()
