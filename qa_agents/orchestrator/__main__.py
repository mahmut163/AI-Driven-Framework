"""Command line: python -m qa_agents.orchestrator [options]

Examples:
  python -m qa_agents.orchestrator                                              local demo, static runner
  python -m qa_agents.orchestrator --runner playwright --headed                 local demo, real browser
  python -m qa_agents.orchestrator --runner playwright --app v1                 the correct version of the local demo
  python -m qa_agents.orchestrator --target toolshop --headed                   practicesoftwaretesting.com
  python -m qa_agents.orchestrator --target toolshop --env with-bugs            the deliberately bugged version
  python -m qa_agents.orchestrator --target toolshop --story purchase --slow-mo 1000
  python -m qa_agents.orchestrator --runner playwright --tag smoke --browsers chromium,firefox
  python -m qa_agents.orchestrator --runner playwright --promote                promote approved changes to the repo
"""
from __future__ import annotations

import argparse
import logging
import sys

from qa_agents.agents.generator.agent import GeneratorAgent
from qa_agents.agents.healer.agent import HealerAgent
from qa_agents.agents.reporter.agent import ReporterAgent
from qa_agents.agents.triage.agent import TriageAgent
from qa_agents.core.console import configure_logging
from qa_agents.core.models import Story
from qa_agents.core.scenarios import find_by_title
from qa_agents.core.settings import ROOT, Settings, Target
from qa_agents.core.trace import Tracer
from qa_agents.llm.client import LLMClient
from qa_agents.orchestrator.approval import AutoApprover, InteractiveApprover
from qa_agents.orchestrator.pipeline import Agents, QAPipeline
from qa_agents.orchestrator.report import write_markdown_report
from qa_agents.tools.precheck import run_checks, wait_for_data_reset
from qa_agents.tools.bug_tracker import FileBugTracker
from qa_agents.tools.evidence import EvidencePackager
from qa_agents.tools.history import TestHistory
from qa_agents.tools.page_registry import PageRegistry
from qa_agents.tools.runners.base import RunnerError, TestRunner
from qa_agents.tools.runners.playwright_runner import PlaywrightRunner
from qa_agents.tools.runners.static_runner import StaticRunner
from qa_agents.tools.workspace import Workspace

log = logging.getLogger("orchestrator")


def parse_args(settings: Settings) -> argparse.Namespace:
    ap = argparse.ArgumentParser(prog="python -m qa_agents.orchestrator", description="Agent-based test pipeline")
    ap.add_argument("--target", choices=list(settings.targets), default=settings.default_target,
                    help="Application under test")
    ap.add_argument("--runner", choices=["static", "playwright"],
                    help="static: fast browserless check (local targets only), playwright: real browser. "
                         "Default: static for local targets, playwright for remote ones")
    ap.add_argument("--headed", action="store_true", help="Show the browser window (playwright)")
    ap.add_argument("--slow-mo", type=int, help="Delay between steps in ms (headed default comes from settings)")
    ap.add_argument("--app", help="Local application version, e.g. v1 / v2 (local targets only)")
    ap.add_argument("--env", help="Remote target environment (config/settings.json -> environments), e.g. with-bugs")
    ap.add_argument("--story", default="all", help="Which user story (default: all stories of the target)")
    ap.add_argument("--tag", choices=["smoke", "regression"], help="Run only tests with this tag")
    ap.add_argument("--browsers", help="Comma-separated browsers: chromium,firefox,webkit (playwright)")
    ap.add_argument("--promote", action="store_true",
                    help="At the end, promote approved tests and fixes from the workspace to the real repo")
    ap.add_argument("--auto-approve", action="store_true", help="Auto-approve human approvals (demo only)")
    ap.add_argument("--verbose", action="store_true")
    return ap.parse_args()


def build_runner(args: argparse.Namespace, settings: Settings, target: Target, workspace: Workspace,
                 registry: PageRegistry) -> TestRunner:
    runner_name = args.runner or ("static" if target.is_local and not args.headed else "playwright")
    if runner_name == "static":
        return StaticRunner(workspace, registry, target, tag=args.tag)
    slow_mo = args.slow_mo if args.slow_mo is not None else (settings.runner.default_slow_mo_ms if args.headed else 0)
    browsers = [b.strip() for b in args.browsers.split(",")] if args.browsers else None
    return PlaywrightRunner(settings, workspace, target, headed=args.headed, slow_mo_ms=slow_mo,
                            tag=args.tag, browsers=browsers, environment=args.env)


def main() -> int:
    settings = Settings.load()
    args = parse_args(settings)
    configure_logging(args.verbose)
    target = settings.target(args.target)

    if args.app and not target.is_local:
        log.error("--app is for local targets only ('%s' is a remote site).", target.name)
        return 2
    try:
        base_url = target.url_for(args.env)
    except ValueError as e:
        log.error("%s", e)
        return 2
    app_version = (args.app or target.local_app.default_version) if target.is_local else None
    if app_version and not target.local_app.version_dir(app_version).is_dir():
        log.error("Application version not found: %s", target.local_app.version_dir(app_version))
        return 2

    stories = Story.load_all(settings.paths.stories(target.name), target.name)
    if args.story != "all" and args.story not in stories:
        log.error("Target '%s' has no story '%s'. Available: %s", target.name, args.story, ", ".join(stories))
        return 2
    selected = list(stories.values()) if args.story == "all" else [stories[args.story]]

    # Remote sites get an environment check first: never run tests (and self-heal/file bugs) while the site is down.
    if not target.is_local:
        wait_for_data_reset(target, say=log.info)
        failed = [c for c in run_checks(target, base_url, settings.precheck.timeout_s) if not c.passed]
        if failed:
            log.error("Environment not ready, tests were not run:\n%s", "\n".join(f"  {c.name}: {c.detail}" for c in failed))
            return 3

    llm = LLMClient(settings.llm)
    tracer = Tracer(settings.paths.traces, f"pipeline_{target.name}")
    versions = settings.prompt_versions
    agents = Agents(
        generator=GeneratorAgent(llm, versions["generator"], tracer),
        triage=TriageAgent(llm, versions["triage"], tracer),
        healer=HealerAgent(llm, versions["healer"], tracer),
        reporter=ReporterAgent(llm, versions["reporter"], tracer),
    )
    registry = PageRegistry.load(settings.paths.page_registries, target.name)
    workspace = Workspace(settings.paths.workspace, settings.paths.ui_tests)
    state = settings.paths.state / target.name

    try:
        runner = build_runner(args, settings, target, workspace, registry)
        pipeline = QAPipeline(
            settings=settings, target=target, agents=agents, runner=runner, workspace=workspace, registry=registry,
            history=TestHistory(state / "history.json", settings.pipeline.history_size),
            bug_tracker=FileBugTracker(state / "bugs.jsonl", target.bug_project_key,
                                       EvidencePackager(settings.paths.evidence / target.name),
                                       lambda title: find_by_title(settings.paths.scenarios(target.name), title)),
            approver=AutoApprover() if args.auto_approve else InteractiveApprover(),
            app_version=app_version,
        )
        log.info("Target: %s (%s) | LLM: %s | Runner: %s%s | Stories: %s",
                 target.name, app_version or base_url, llm.mode, runner.name,
                 " (headed)" if args.headed else "", ", ".join(s.id for s in selected))
        result = pipeline.run(selected)
    except RunnerError as e:
        log.error("\nThe test runner could not start:\n%s", e)
        return 1
    if result is None:
        return 1

    outcome, summary = result
    if args.promote:
        pipeline.promote()
    report = write_markdown_report(settings.paths.reports, outcome, summary, target=target.name,
                                   app_version=app_version, runner=runner.name,
                                   scenarios_dir=settings.paths.scenarios(target.name).relative_to(ROOT).as_posix())
    log.info("\nReport: %s\nBug records: %s\nTrace: %s", report.relative_to(ROOT).as_posix(),
             (state / "bugs.jsonl").relative_to(ROOT).as_posix(), tracer.path.name)
    if outcome.environment_down:
        log.error("\nThe run could not be evaluated because of an environment problem (exit code 3).")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
