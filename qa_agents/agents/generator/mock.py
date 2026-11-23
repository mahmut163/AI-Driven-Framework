"""Mock policy of the test generator: picks the target's templates by keyword.

With a real model, prompt_v1.md + the target's CONTEXT.md are used instead.
Deliberate weakness: for a criterion it does not recognise it writes a test without assertions (eval: gen-003).
"""
from __future__ import annotations

from qa_agents.agents.generator import spec_builder
from qa_agents.agents.generator.templates import shopdemo, toolshop

TEMPLATE_SETS = {
    "shopdemo": shopdemo.TEMPLATES,
    "toolshop": toolshop.TEMPLATES,
}


def respond(task: dict) -> dict:
    rules = TEMPLATE_SETS.get(task.get("target", ""))
    if rules is None:
        return {"files": [], "coverage": [], "assumptions": [f"no templates for '{task.get('target')}'"]}
    return spec_builder.build(task, rules)
