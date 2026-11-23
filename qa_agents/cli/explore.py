"""Exploratory testing of one screen with the explorer agent.

    python -m qa_agents.cli.explore toolshop --screen register            # explore one screen
    python -m qa_agents.cli.explore toolshop --screen register --headed   # watch the browser
    python -m qa_agents.cli.explore toolshop --screen register --dry-run  # print the browsing task, no browser
    python -m qa_agents.cli.explore toolshop --list                       # screens configured for exploration

Two steps:
  1. Browse (browser-use, anthropic mode only): a language model uses the real site within the rules of
     qa_agents/agents/explorer/guard.py and reports what it did and what looked wrong. In mock mode this step is
     replaced by the reviewed inventory (no browser, no key), so the pipeline and its tests run anywhere.
  2. Analyse (ExplorerAgent, measured by evals): compares that report with the inventory, the coverage map and the
     known bugs: coverage gaps, suspected new bugs, already known bugs, proposed scenarios.

Writes output/exploration/<target>/<screen>.json and .md. Nothing goes into the tests by itself: a person reviews the
report and updates the coverage map, the scenarios and the tests.
Exit code 1 when the browsing model broke a rule (the report says which).
"""
from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_agents.agents.explorer import browser
from qa_agents.agents.explorer.agent import ExplorerAgent
from qa_agents.core.console import configure_logging
from qa_agents.core.contracts import stamp
from qa_agents.core.settings import ROOT, Settings
from qa_agents.core.trace import Tracer
from qa_agents.llm.client import LLMClient

log = logging.getLogger("explore")


def known_bugs(settings: Settings, target: str) -> list[str]:
    """The texts of the known bugs ('Known bug (CART-S18): ...') from test-support/<target>/data/known-bugs.ts."""
    path = settings.paths.test_support / target / "data" / "known-bugs.ts"
    if not path.exists():
        return []
    return re.findall(r"'(Known bug \([^']+)'", path.read_text(encoding="utf-8"))


def mock_observations(screen: str, inventory: list[dict]) -> dict:
    """Mock mode: no browser. What the inventory already shows stands in for the browsing model's report."""
    issues = [{"title": f"button without text or accessible name on {screen}", "kind": "accessibility",
               "steps": [f"open the {screen} screen", "move to the button with a screen reader"],
               "expected": "the button says what it does", "actual": "it is announced as just 'button'",
               "evidence": item["key"]} for item in inventory if item.get("unnamed")]
    return {"screen": screen, "visited": [], "producer": "mock (inventory, no browser)",
            "observations": [{"area": item["key"], "action": "seen in the inventory", "result": "present"}
                             for item in inventory],
            "issues": issues}


def explore(settings: Settings, target: str, screen: str, *, headless: bool = True, dry_run: bool = False,
            llm: LLMClient | None = None) -> tuple[dict, list[str]]:
    """Runs both steps for one screen and writes the report. Returns (report, rule violations)."""
    config = settings.targets[target].explore or {}
    screens = config.get("screens", {})
    if screen not in screens:
        raise SystemExit(f"Screen '{screen}' is not configured for exploration. Configured: {', '.join(screens)}")
    spec = screens[screen]
    base_url = settings.targets[target].base_url
    start_url = urljoin(base_url.rstrip("/") + "/", spec["url"].lstrip("/"))
    allowed = config.get("allowed_domains") or [urlparse(base_url).hostname]
    inventory_doc = _read_json(settings.paths.inventory_baselines(target) / f"{screen}.json")
    inventory = inventory_doc["items"] if inventory_doc else []
    coverage_path = settings.paths.inventory_baselines(target).parent / "coverage" / (spec.get("coverage") or "-")
    coverage_map = coverage_path.read_text(encoding="utf-8") if coverage_path.is_file() else ""

    task = browser.render_task(base_url=base_url, screen=screen, start_url=start_url, goal=spec["goal"],
                               inventory=inventory, allowed_domains=allowed)
    if dry_run:
        print(task)
        return {}, []

    llm = llm or LLMClient(settings.llm)
    if llm.mode == "mock":
        observations, violations = mock_observations(screen, inventory), []
    else:
        log.info("Browsing %s with browser-use (%s, at most %s steps)...", start_url, settings.llm.model,
                 config.get("max_steps", 40))
        result = browser.browse(task=task, start_url=start_url, allowed_domains=allowed, model=settings.llm.model,
                                max_steps=config.get("max_steps", 40), headless=headless)
        observations, violations = result.report, result.violations
        observations["steps"] = [s.__dict__ for s in result.steps]

    agent = ExplorerAgent(llm, settings.prompt_versions["explorer"], Tracer(settings.paths.traces, "explore"))
    analysis = agent.analyse(screen=screen, goal=spec["goal"], observations=observations, inventory=inventory,
                             coverage_map=coverage_map, known_bugs=known_bugs(settings, target))
    report = stamp({"target": target, "screen": screen, "start_url": start_url, "llm_mode": llm.mode,
                    "violations": violations, "observations": observations, "analysis": analysis},
                   kind="exploration", producer=f"explorer/{settings.prompt_versions['explorer']}")
    out = settings.paths.exploration / target
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{screen}.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    (out / f"{screen}.md").write_text(to_markdown(report, coverage_path if coverage_map else None), encoding="utf-8")
    return report, violations


def to_markdown(report: dict, coverage_path: Path | None) -> str:
    a = report["analysis"]
    lines = [f"# Exploration: {report['target']} / {report['screen']}", "",
             f"- start: {report['start_url']}", f"- mode: {report['llm_mode']} ({report['producer']}, "
             f"{report['generatedAt']})",
             f"- coverage map: {coverage_path.relative_to(ROOT) if coverage_path else 'none for this screen'}", ""]
    if report["violations"]:
        lines += ["## RULE VIOLATIONS: do not build on this run", ""] + [f"- {v}" for v in report["violations"]] + [""]
    lines += ["## Summary", "", a.get("summary", ""), ""]
    lines += ["## Suspected new bugs", ""]
    if not a.get("suspected_bugs"):
        lines.append("- none")
    for bug in a.get("suspected_bugs", []):
        lines.append(f"- **{bug['title']}** ({bug.get('kind', '')}, confidence {bug.get('confidence', '-')})")
        for step in bug.get("steps", []):
            lines.append(f"  1. {step}")
        if bug.get("expected"):
            lines += [f"  - expected: {bug['expected']}", f"  - actual: {bug.get('actual', '')}",
                      f"  - evidence: {bug.get('evidence', '')}"]
    lines += ["", "## Already known", ""]
    lines += [f"- {k['title']} → {k['known_bug']}" for k in a.get("already_known", [])] or ["- none"]
    lines += ["", "## Coverage gaps", ""]
    lines += [f"- **{g['subject']}**: {g['why']} → proposed test: _{g['proposed_test']}_"
              for g in a.get("coverage_gaps", [])] or ["- none"]
    lines += ["", "## Proposed scenarios", ""]
    lines += [f"- [{s.get('priority', '')}] {s['title']} ({s.get('type', '')})" for s in a.get("proposed_scenarios", [])] \
        or ["- none"]
    lines += ["", "Review before use: update the coverage map, then write scenarios and tests the usual way.", ""]
    return "\n".join(lines)


def _read_json(path: Path) -> dict | None:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target")
    parser.add_argument("--screen")
    parser.add_argument("--list", action="store_true", help="list the screens configured for exploration")
    parser.add_argument("--headed", action="store_true", help="show the browser")
    parser.add_argument("--dry-run", action="store_true", help="print the browsing task; no browser, no model")
    args = parser.parse_args(argv)
    configure_logging()
    settings = Settings.load()
    if args.target not in settings.targets:
        parser.error(f"unknown target '{args.target}'")
    screens = (settings.targets[args.target].explore or {}).get("screens", {})
    if args.list or not args.screen:
        for name, spec in screens.items():
            print(f"{name:16} {spec['url']:16} {spec['goal']}")
        return 0 if args.list else 2
    try:
        report, violations = explore(settings, args.target, args.screen, headless=not args.headed,
                                     dry_run=args.dry_run)
    except browser.ExplorationError as e:
        log.error("Exploration not started: %s", e)
        return 1
    if args.dry_run:
        return 0
    analysis = report["analysis"]
    out = settings.paths.exploration / args.target / f"{args.screen}.md"
    log.info("%s: %d suspected new bugs, %d already known, %d coverage gaps. Report: %s", args.screen,
             len(analysis.get("suspected_bugs", [])), len(analysis.get("already_known", [])),
             len(analysis.get("coverage_gaps", [])), out)
    if violations:
        log.error("The browsing model broke %d rule(s): see the top of the report.", len(violations))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
