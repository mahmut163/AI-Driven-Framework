"""Command line: python -m qa_agents.evals [options]

  python -m qa_agents.evals                          all agents, trial count from settings
  python -m qa_agents.evals --agent healer           a single agent
  python -m qa_agents.evals --trials 5 --noise 0.15  in mock mode, imitate a model that occasionally fails

Exit code is 1 when any agent is below its threshold (usable as a CI gate).
"""
from __future__ import annotations

import argparse
import json
import logging
import random
import sys
import time

from qa_agents.agents.explorer.agent import ExplorerAgent
from qa_agents.agents.generator.agent import GeneratorAgent
from qa_agents.agents.healer.agent import HealerAgent
from qa_agents.agents.reporter.agent import ReporterAgent
from qa_agents.agents.triage.agent import TriageAgent
from qa_agents.core.console import configure_logging
from qa_agents.core.settings import ROOT, Settings
from qa_agents.core.trace import Tracer
from qa_agents.evals.judge import Judge
from qa_agents.evals.runner import AgentScore, evaluate, find_regressions
from qa_agents.llm.client import LLMClient

log = logging.getLogger("evals")
AGENT_TYPES = {cls.name: cls for cls in (GeneratorAgent, TriageAgent, HealerAgent, ReporterAgent, ExplorerAgent)}


def _print_table(scores: dict[str, AgentScore], trials: int) -> None:
    log.info("%-11s%-8s%5s%9s%9s%7s  %s", "Agent", "Prompt", "Cases", "pass@k", "pass^k", "Thr.", "Status")
    log.info("-" * 58)
    for s in scores.values():
        log.info("%-11s%-8s%5d%9.2f%9.2f%7.2f  %s", s.agent, s.prompt_version, len(s.cases), s.pass_at_k,
                 s.pass_all_k, s.threshold, "PASS" if s.passed else "FAIL")

    log.info("\nFailing cases:")
    failures = [(s.agent, c) for s in scores.values() for c in s.cases if not c.pass_all_k]
    if not failures:
        log.info("  none")
    for agent, case in failures:
        ok = sum(t.passed for t in case.trials)
        log.info("  [%s] %s - %s  (%d/%d trials passed)", agent, case.id, case.description, ok, trials)
        first_failed = next(t for t in case.trials if not t.passed)
        for check in first_failed.checks:
            if not check["passed"]:
                log.info("      [X] %s: %s", check["name"], check["detail"])


def main() -> int:
    ap = argparse.ArgumentParser(prog="python -m qa_agents.evals")
    ap.add_argument("--agent", choices=["all", *AGENT_TYPES], default="all")
    ap.add_argument("--trials", type=int)
    ap.add_argument("--noise", type=float, default=0.0, help="Mock only: probability of an incomplete answer (0-1)")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    configure_logging()

    settings = Settings.load()
    trials = args.trials or settings.eval.trials
    llm = LLMClient(settings.llm)
    tracer = Tracer(settings.paths.traces, "eval")
    rng = random.Random(args.seed)
    names = list(AGENT_TYPES) if args.agent == "all" else [args.agent]

    log.info("LLM: %s | trials (k): %d | noise: %s\n", llm.mode, trials, args.noise)
    scores = {}
    for name in names:
        agent = AGENT_TYPES[name](llm, settings.prompt_versions[name], tracer, noise=args.noise, rng=rng)
        scores[name] = evaluate(agent, settings, Judge(llm), trials)
    _print_table(scores, trials)

    results_dir = settings.paths.eval_results
    previous = sorted(results_dir.glob("eval_*.json"))
    regressions = find_regressions(scores, previous[-1] if previous else None)
    if previous:
        log.info("\nREGRESSION vs the previous run: %s", ", ".join(regressions) or "none")

    results_dir.mkdir(parents=True, exist_ok=True)
    out = results_dir / f"eval_{time.strftime('%Y%m%d_%H%M%S')}.json"
    out.write_text(json.dumps({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "llm_mode": llm.mode, "trials": trials,
                               "noise": args.noise, "agents": {n: s.to_dict() for n, s in scores.items()}},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    log.info("\nResult file: %s", out.relative_to(ROOT))
    return 0 if all(s.passed for s in scores.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
