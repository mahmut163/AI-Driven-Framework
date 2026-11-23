from __future__ import annotations

from qa_agents.agents.base import Agent
from qa_agents.agents.triage import mock
from qa_agents.core.models import TestResult, TriageDecision


class TriageAgent(Agent):
    """Classifies the root cause of a failed test: locator changed / product bug / flaky."""

    name = "triage"
    mock_policy = staticmethod(mock.respond)

    def classify(self, result: TestResult, dom_snapshot: str, history: list[str]) -> TriageDecision:
        task = {
            "test": result.title,
            "error": result.failure.summary if result.failure else "",
            "dom_snapshot": dom_snapshot,
            "history": history,
        }
        return TriageDecision.from_output(self.run(task))
