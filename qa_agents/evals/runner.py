"""Runs the agents k times against their golden sets and computes pass@k / pass^k.

  pass@k = passed in AT LEAST ONE of k trials   ("can it do it?")
  pass^k = passed in ALL k trials               ("is it reliable?")  <- the threshold applies to this
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from qa_agents.agents.base import Agent
from qa_agents.core.jsonio import read_jsonl
from qa_agents.core.settings import Settings
from qa_agents.evals.graders import GRADERS
from qa_agents.evals.judge import Judge

DATASETS_DIR = Path(__file__).parent / "datasets"


@dataclass
class Trial:
    passed: bool
    checks: list[dict]


@dataclass
class CaseResult:
    id: str
    description: str
    trials: list[Trial]

    @property
    def pass_at_k(self) -> bool:
        return any(t.passed for t in self.trials)

    @property
    def pass_all_k(self) -> bool:
        return all(t.passed for t in self.trials)


@dataclass
class AgentScore:
    agent: str
    prompt_version: str
    threshold: float
    cases: list[CaseResult] = field(default_factory=list)

    @property
    def pass_at_k(self) -> float:
        return sum(c.pass_at_k for c in self.cases) / len(self.cases)

    @property
    def pass_all_k(self) -> float:
        return sum(c.pass_all_k for c in self.cases) / len(self.cases)

    @property
    def passed(self) -> bool:
        return self.pass_all_k >= self.threshold

    def to_dict(self) -> dict:
        return {
            "prompt_version": self.prompt_version,
            "threshold": self.threshold,
            "pass@k": round(self.pass_at_k, 3),
            "pass^k": round(self.pass_all_k, 3),
            "status": "PASS" if self.passed else "FAIL",
            "cases": [{"id": c.id, "description": c.description, "pass@k": c.pass_at_k, "pass^k": c.pass_all_k,
                       "trials": [asdict(t) for t in c.trials]} for c in self.cases],
        }


def evaluate(agent: Agent, settings: Settings, judge: Judge, trials: int) -> AgentScore:
    grader = GRADERS[agent.name]
    score = AgentScore(agent.name, agent.prompt_version, settings.eval.thresholds.get(agent.name, 1.0))
    for case in read_jsonl(DATASETS_DIR / f"{agent.name}.jsonl"):
        case_trials = []
        for _ in range(trials):
            output = agent.run(case["input"])
            checks = grader(case, output, settings) + judge.grade(agent.name, case, output)
            case_trials.append(Trial(all(c.passed for c in checks), [asdict(c) for c in checks]))
        score.cases.append(CaseResult(case["id"], case.get("description", ""), case_trials))
    return score


def find_regressions(current: dict[str, AgentScore], previous_file: Path | None) -> list[str]:
    """Cases that passed pass^k in the previous run and fail in this one."""
    if previous_file is None:
        return []
    previous = json.loads(previous_file.read_text(encoding="utf-8")).get("agents", {})
    regressions = []
    for name, score in current.items():
        before = {c["id"]: c["pass^k"] for c in previous.get(name, {}).get("cases", [])}
        regressions += [f"{name}/{c.id}" for c in score.cases if before.get(c.id) and not c.pass_all_k]
    return regressions
