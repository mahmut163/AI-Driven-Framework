"""The wait around a site's scheduled data reload (settings.json -> targets.<t>.data_reset)."""
import unittest
from datetime import datetime, timezone

from qa_agents.core.settings import DataReset, Settings
from qa_agents.tools.precheck import wait_for_data_reset

HOURLY = DataReset(every_minutes=60, at_minute=0, guard_before_minutes=2, settle_after_minutes=2)


def at(hour: int, minute: int, second: int = 0) -> datetime:
    return datetime(2026, 11, 19, hour, minute, second, tzinfo=timezone.utc)


class DataResetWindowTests(unittest.TestCase):
    def test_no_wait_in_the_middle_of_the_hour(self):
        self.assertEqual(HOURLY.seconds_to_wait(at(10, 30)), 0)

    def test_no_wait_right_at_the_edges_of_the_window(self):
        self.assertEqual(HOURLY.seconds_to_wait(at(10, 2)), 0)
        self.assertEqual(HOURLY.seconds_to_wait(at(10, 58)), 0)

    def test_just_before_the_reset_waits_until_it_has_settled(self):
        # 10:59:00 -> reset at 11:00 -> settled at 11:02 = 180 s
        self.assertAlmostEqual(HOURLY.seconds_to_wait(at(10, 59)), 180)

    def test_just_after_the_reset_waits_for_the_rest_of_the_settle_time(self):
        self.assertAlmostEqual(HOURLY.seconds_to_wait(at(11, 0, 30)), 90)


class WaitForDataResetTests(unittest.TestCase):
    def test_toolshop_waits_inside_the_window_and_says_why(self):
        target = Settings.load().target("toolshop")
        slept, said = [], []
        waited = wait_for_data_reset(target, now=lambda: at(13, 59), sleep=slept.append, say=said.append)
        self.assertGreater(waited, 0)
        self.assertEqual(slept, [waited])
        self.assertIn("reloads its data", said[0])

    def test_a_target_without_a_reset_never_waits(self):
        target = Settings.load().target("shopdemo")
        slept = []
        self.assertEqual(wait_for_data_reset(target, now=lambda: at(13, 59), sleep=slept.append), 0)
        self.assertEqual(slept, [])


if __name__ == "__main__":
    unittest.main()
