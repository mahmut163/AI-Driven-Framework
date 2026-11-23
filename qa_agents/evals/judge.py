"""LLM-as-judge: scores quality that code cannot measure, against a rubric.

Disabled in mock mode. In real mode it asks the judge model the yes/no questions in
qa_agents/evals/rubrics/<agent>.md. Before trusting the judge, measure its agreement with human-scored examples.
"""
from __future__ import annotations

import json
from pathlib import Path

from qa_agents.core.jsonio import parse_model_json
from qa_agents.core.quality_gates import Check
from qa_agents.llm.client import LLMClient

RUBRICS_DIR = Path(__file__).parent / "rubrics"

JUDGE_SYSTEM_PROMPT = """You are an impartial evaluator. You will get a rubric, a task and an agent output.
Answer each rubric question with "yes" or "no" using only the given information, with a one-sentence reason.
If unsure, answer "no". Return only this JSON:
{"items": [{"question": "...", "answer": "yes|no", "reason": "..."}]}"""


class Judge:
    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm

    @property
    def enabled(self) -> bool:
        return self._llm.mode != "mock"

    def grade(self, agent_name: str, case: dict, output: dict) -> list[Check]:
        rubric = RUBRICS_DIR / f"{agent_name}.md"
        if not self.enabled or not rubric.exists():
            return []
        payload = {"rubric": rubric.read_text(encoding="utf-8"), "task": case["input"], "output": output}
        raw = self._llm.complete(JUDGE_SYSTEM_PROMPT, json.dumps(payload, ensure_ascii=False))
        try:
            items = parse_model_json(raw).get("items", [])
        except (ValueError, json.JSONDecodeError) as e:
            return [Check("judge answer readable", False, str(e))]
        return [Check(f"judge: {i.get('question')}", i.get("answer") == "yes", i.get("reason", "")) for i in items]
