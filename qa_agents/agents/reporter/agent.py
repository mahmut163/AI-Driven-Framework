from __future__ import annotations

from qa_agents.agents.base import Agent
from qa_agents.agents.reporter import mock
from qa_agents.core.models import RunOutcome


class ReporterAgent(Agent):
    """Produces a short summary of the run results."""

    name = "reporter"
    mock_policy = staticmethod(mock.respond)

    @staticmethod
    def task_for(outcome: RunOutcome) -> dict:
        return {
            "results": [r.to_report_item() for r in outcome.results],
            "bugs": [{"key": b.key, "test": b.title} for b in outcome.bugs + outcome.reused_bugs],
        }

    def summarize(self, outcome: RunOutcome) -> dict:
        return self.run(self.task_for(outcome))
