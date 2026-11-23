"""Browsing step of the exploration: a browser-use agent explores one screen of the real site.

browser-use (https://github.com/browser-use/browser-use) drives a real Chromium with a language model: it reads the
page, decides what to click or type next, and repeats until the task is done. It is imported only here and only in
anthropic mode, so mock mode, the unit tests and CI need neither the package nor a key.

    pip install -r requirements-explorer.txt      (browser-use, Python 3.11+)
    uvx browser-use install                       (Chromium for browser-use, if not installed yet)
    set ANTHROPIC_API_KEY=...                     (the same key the other agents use)

The library's API has changed between versions; everything version-specific is in `_run_browser_use` and
`_steps_from_history`, so an upgrade touches only those two functions.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from qa_agents.agents.explorer.guard import Step, audit

BROWSE_PROMPT = Path(__file__).parent / "browse_prompt_v1.md"


class ExplorationError(RuntimeError):
    pass


@dataclass
class BrowseResult:
    report: dict                      # the model's JSON answer (screen, visited, observations, issues)
    steps: list[Step] = field(default_factory=list)
    visited: list[str] = field(default_factory=list)
    violations: list[str] = field(default_factory=list)


def render_task(*, base_url: str, screen: str, start_url: str, goal: str, inventory: list[dict],
                allowed_domains: list[str]) -> str:
    known = "\n".join(f"- {item['kind']}: {item.get('label') or item.get('text') or item.get('testId') or item['key']}"
                      for item in inventory) or "- (no inventory yet)"
    return (BROWSE_PROMPT.read_text(encoding="utf-8")
            .replace("{{BASE_URL}}", base_url).replace("{{SCREEN}}", screen).replace("{{START_URL}}", start_url)
            .replace("{{GOAL}}", goal).replace("{{INVENTORY}}", known)
            .replace("{{ALLOWED_DOMAINS}}", ", ".join(allowed_domains)))


def browse(*, task: str, start_url: str, allowed_domains: list[str], model: str, max_steps: int,
           headless: bool) -> BrowseResult:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise ExplorationError("ANTHROPIC_API_KEY is not set: the browsing model needs it (mock mode does not)")
    try:
        import browser_use  # noqa: F401
    except ImportError as e:
        raise ExplorationError("browser-use is not installed: pip install -r requirements-explorer.txt") from e
    history = asyncio.run(_run_browser_use(task, start_url, allowed_domains, model, max_steps, headless))
    raw = history.final_result() or ""
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        raise ExplorationError(f"the browsing model answered without JSON: {raw[:300]}")
    report = json.loads(match.group(0))
    visited = [u for u in (history.urls() or []) if u]
    steps = _steps_from_history(history)
    return BrowseResult(report, steps, visited, audit(steps, visited, allowed_domains))


async def _run_browser_use(task: str, start_url: str, allowed_domains: list[str], model: str, max_steps: int,
                           headless: bool):
    from browser_use import Agent, Browser, ChatAnthropic

    # The domain allowlist is enforced by the browser, not by the prompt.
    browser = Browser(headless=headless, allowed_domains=allowed_domains)
    agent = Agent(
        task=task,
        llm=ChatAnthropic(model=model),
        browser=browser,
        # Opens the screen before the model takes over, so its first step is already on the right page.
        initial_actions=[{"navigate": {"url": start_url, "new_tab": False}}],
    )
    try:
        return await agent.run(max_steps=max_steps)
    finally:
        for close in ("kill", "stop", "close"):
            if hasattr(browser, close):
                await getattr(browser, close)()
                break


def _steps_from_history(history) -> list[Step]:
    """browser-use's model_actions(): [{'<action>': {params}, 'interacted_element': <element or None>}, ...]."""
    steps = []
    for entry in history.model_actions() or []:
        name = next((k for k in entry if k != "interacted_element"), "")
        params = entry.get(name) or {}
        element = entry.get("interacted_element")
        element_text = ""
        if element is not None:
            attributes = getattr(element, "attributes", {}) or {}
            element_text = (getattr(element, "node_text", "") or attributes.get("aria-label") or
                            attributes.get("value") or attributes.get("title") or "")
        steps.append(Step(action=name, text=str(params.get("text", "")), element=str(element_text),
                          url=str(params.get("url", ""))))
    return steps
