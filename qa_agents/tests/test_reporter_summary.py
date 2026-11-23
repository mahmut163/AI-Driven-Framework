import unittest

from qa_agents.agents.reporter import mock


class ReporterSummaryTests(unittest.TestCase):
    def test_zero_parts_are_left_out(self):
        results = [{"test": f"t{i}", "status": "passed", "healed": False} for i in range(9)]
        self.assertEqual(mock.respond({"results": results, "bugs": []})["summary"], "9 of 9 tests passed.")

    def test_failures_heals_and_bugs_are_mentioned(self):
        results = [{"test": "t1", "status": "passed", "healed": True},
                   {"test": "t2", "status": "failed", "healed": False}]
        summary = mock.respond({"results": results, "bugs": [{"key": "SHOP-101", "test": "t2"}]})["summary"]
        self.assertEqual(summary, "1 of 2 tests passed, 1 failed. 1 passed after a self-heal (human-approved). "
                                  "1 bug record(s).")


class ReportFactCheckTests(unittest.TestCase):
    """The pipeline never shows an agent's numbers unchecked (real case: 8 skipped tests reported as passed)."""

    TASK = {"results": [{"test": "setup", "status": "failed", "healed": False}]
            + [{"test": f"t{i}", "status": "skipped", "healed": False} for i in range(8)],
            "bugs": [{"key": "TOOL-101", "test": "setup"}]}

    def test_skipped_counted_as_passed_is_caught_and_replaced(self):
        from qa_agents.core.quality_gates import check_report_summary, factual_summary, report_truth
        out = mock.respond(self.TASK)
        self.assertFalse(all(c.passed for c in check_report_summary(self.TASK, out)))
        self.assertEqual(factual_summary(report_truth(self.TASK)),
                         "0 of 9 tests passed, 1 failed, 8 skipped. 1 bug record(s).")
