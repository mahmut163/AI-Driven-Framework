"""The flow's rule layer: environment/data problems never reach an agent; no self-heal, no bugs."""
import unittest

from qa_agents.core.locators import Locator
from qa_agents.core.models import FailureClass, Failure, FailureKind, TestResult, TestStatus
from qa_agents.core.settings import Settings
from qa_agents.orchestrator.pipeline import Agents, QAPipeline


class _Runner:
    name = "fake"

    def __init__(self, results):
        self.calls = 0
        self._results = results

    def run(self, _version):
        self.calls += 1
        return self._results


class _Unexpected:
    """Breaks the test when called: the rule layer must never reach these components."""

    def __getattr__(self, name):
        raise AssertionError(f"unexpected call: {name}")


class _History:
    def get(self, _test_id):
        return []


def _pipeline(results):
    settings = Settings.load()
    runner = _Runner(results)
    pipeline = QAPipeline(settings=settings, target=settings.target("shopdemo"),
                          agents=Agents(_Unexpected(), _Unexpected(), _Unexpected(), _Unexpected()),
                          runner=runner, workspace=_Unexpected(), registry=_Unexpected(), history=_History(),
                          bug_tracker=_Unexpected(), approver=_Unexpected(), app_version="v2")
    return pipeline, runner


def _failed(title, summary, raw="", kind=FailureKind.ELEMENT_MISSING, css="#login-button"):
    return TestResult("a.spec.ts", title, TestStatus.FAILED, Failure(kind, summary, Locator.from_css(css), raw=raw))


class PipelineRuleTests(unittest.TestCase):
    def test_environment_failure_blocks_heal_and_bug(self):
        results = [_failed("login", "Error: #login-button not found", "net::ERR_CONNECTION_REFUSED"),
                   _failed("cart", "Error: #cart not found", css="#cart")]
        pipeline, runner = _pipeline(results)
        outcome = pipeline._stabilize()
        self.assertEqual(runner.calls, 1)  # not run again
        self.assertTrue(outcome.environment_down)
        self.assertEqual({u.test: u.failure_class for u in outcome.unresolved},
                         {"login": FailureClass.ENVIRONMENT, "cart": FailureClass.LOCATOR})
        self.assertEqual((outcome.heals, outcome.bugs), ([], []))

    def test_one_environment_signal_marks_the_whole_group(self):
        # Two failures with the same signature form one group; an environment signal in one makes the group environment.
        results = [_failed("cart", "Error: #login-button not found"),
                   _failed("login", "Error: #login-button not found", "net::ERR_NAME_NOT_RESOLVED")]
        outcome = _pipeline(results)[0]._stabilize()
        self.assertEqual({u.failure_class for u in outcome.unresolved}, {FailureClass.ENVIRONMENT})

    def test_test_data_problem_goes_to_human_without_agent(self):
        pipeline, _ = _pipeline([_failed("register", "409 Conflict: user already exists", kind=FailureKind.OTHER)])
        outcome = pipeline._stabilize()
        self.assertEqual([u.failure_class for u in outcome.unresolved], [FailureClass.TEST_DATA])
        self.assertFalse(outcome.environment_down)


if __name__ == "__main__":
    unittest.main()
