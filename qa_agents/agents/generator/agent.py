from __future__ import annotations

from pathlib import Path

from qa_agents.agents.base import Agent
from qa_agents.agents.generator import mock
from qa_agents.core.models import Story


class GeneratorAgent(Agent):
    """Writes Playwright tests from a user story and its acceptance criteria.

    The prompt stays generic; target-specific knowledge (page objects, test data) is added to the task
    from the target's ui-tests/<target>/CONTEXT.md.
    """

    name = "generator"
    mock_policy = staticmethod(mock.respond)

    def generate(self, story: Story, ui_root: Path) -> dict:
        context_file = ui_root / story.target / "CONTEXT.md"
        context = context_file.read_text(encoding="utf-8") if context_file.exists() else ""
        return self.run(story.to_task(context))
