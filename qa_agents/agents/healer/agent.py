from __future__ import annotations

from qa_agents.agents.base import Agent
from qa_agents.agents.healer import mock
from qa_agents.core.locators import Locator
from qa_agents.core.models import HealProposal


class HealerAgent(Agent):
    """Proposes a fix for a changed locator in the page object (does not apply it; the pipeline decides)."""

    name = "healer"
    mock_policy = staticmethod(mock.respond)

    def propose(self, page_object_path: str, page_object_source: str, broken: Locator, dom_snapshot: str) -> tuple[dict, HealProposal]:
        task = {
            "page_object_path": page_object_path,
            "page_object_source": page_object_source,
            "broken_locator": broken.css,
            "dom_snapshot": dom_snapshot,
        }
        output = self.run(task)
        return output, HealProposal.from_output(output)
