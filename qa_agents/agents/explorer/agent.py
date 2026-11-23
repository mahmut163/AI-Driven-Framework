from __future__ import annotations

from qa_agents.agents.base import Agent
from qa_agents.agents.explorer import mock


class ExplorerAgent(Agent):
    """Analysis step of the exploration: what the browsing model found that the team does not have yet.

    The browsing itself (browser-use) is in browser.py; this agent only reads its report next to the inventory, the
    coverage map and the known bugs, so it can be measured with evals like the other agents.
    """

    name = "explorer"
    mock_policy = staticmethod(mock.respond)

    def analyse(self, *, screen: str, goal: str, observations: dict, inventory: list[dict], coverage_map: str,
                known_bugs: list[str]) -> dict:
        return self.run({
            "screen": screen,
            "goal": goal,
            "observations": observations,
            "inventory": inventory,
            "coverage_map": coverage_map,
            "known_bugs": known_bugs,
        })
