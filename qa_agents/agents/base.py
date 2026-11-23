"""Common skeleton for every agent.

Each agent:
  1. loads prompt_<version>.md from its own folder as the system prompt,
  2. sends the task to the model as JSON,
  3. extracts JSON from the answer,
  4. writes the call to the trace.

In mock mode the agent's `mock.py` `respond()` function runs instead of the model.
"""
from __future__ import annotations

import json
import random
import time
from pathlib import Path
from typing import Callable, ClassVar

from qa_agents.core.jsonio import parse_model_json
from qa_agents.core.trace import NullTracer, Tracer
from qa_agents.llm.client import LLMClient

MockPolicy = Callable[[dict], dict]


class Agent:
    name: ClassVar[str]
    mock_policy: ClassVar[MockPolicy]

    def __init__(self, llm: LLMClient, prompt_version: str, tracer: Tracer | NullTracer | None = None,
                 *, noise: float = 0.0, rng: random.Random | None = None) -> None:
        self._llm = llm
        self.prompt_version = prompt_version
        self._tracer = tracer or NullTracer()
        self._noise = noise
        self._rng = rng or random.Random()
        prompt_path = Path(__file__).parent / self.name / f"prompt_{prompt_version}.md"
        self._system_prompt = prompt_path.read_text(encoding="utf-8")

    def run(self, task: dict) -> dict:
        """Raw call: task dict -> output dict. Evals use this method."""
        started = time.perf_counter()
        raw = self._llm.complete(self._system_prompt, json.dumps(task, ensure_ascii=False, indent=2),
                                 mock=lambda: json.dumps(self._mock_response(task), ensure_ascii=False))
        try:
            output = parse_model_json(raw)
        except (ValueError, json.JSONDecodeError) as e:
            output = {"_error": f"could not parse JSON: {e}"}
        self._tracer.log(agent=self.name, prompt_version=self.prompt_version, task=task, raw=raw,
                         output=output, duration_ms=int((time.perf_counter() - started) * 1000))
        return output

    def _mock_response(self, task: dict) -> dict:
        output = type(self).mock_policy(task)
        # noise > 0: imitates a model that sometimes answers incompletely (shows pass@k vs pass^k)
        if self._noise and output and self._rng.random() < self._noise:
            output = dict(output)
            output.pop(self._rng.choice(sorted(output)))
        return output
