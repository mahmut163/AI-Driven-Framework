"""The end-to-end flow that drives the agents.

    Stories ─► Test generator ─► Quality gate ─► Runner ─┐
                                                         │
       ┌─────────────────────────────────────────────────┘
       ▼
    Each distinct failure is first classified by rule (environment -> test data -> locator -> app bug):
       environment / test data ─► stop, leave to a human (no self-heal, no bug)
       others ─► Triage agent (within the rule's bounds):
           locator changed ─► Self-heal ─► Quality gate ─► (code changed, run again)
           product bug     ─► Bug record + evidence package (never a second record for the same failure)
           flaky           ─► run again
    Stop at the first round without code changes ─► Report
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

from qa_agents.agents.generator.agent import GeneratorAgent
from qa_agents.agents.healer.agent import HealerAgent
from qa_agents.agents.reporter.agent import ReporterAgent
from qa_agents.agents.triage.agent import TriageAgent
from qa_agents.core import failure_rules, quality_gates
from qa_agents.core.models import (AppliedHeal, FailureClass, RunOutcome, Story, TestResult, TriageCategory,
                         UnresolvedFailure)
from qa_agents.core.quality_gates import Check
from qa_agents.core.settings import Settings, Target
from qa_agents.orchestrator.approval import Approver
from qa_agents.tools.bug_tracker import BugTracker
from qa_agents.tools.formatter import format_files
from qa_agents.tools.history import TestHistory
from qa_agents.tools.page_registry import PageRegistry, PageSpec
from qa_agents.tools.runners.base import TestRunner
from qa_agents.tools.workspace import Workspace

log = logging.getLogger(__name__)


@dataclass
class Agents:
    generator: GeneratorAgent
    triage: TriageAgent
    healer: HealerAgent
    reporter: ReporterAgent


class QAPipeline:
    def __init__(self, *, settings: Settings, target: Target, agents: Agents, runner: TestRunner,
                 workspace: Workspace, registry: PageRegistry, history: TestHistory, bug_tracker: BugTracker,
                 approver: Approver, app_version: str | None) -> None:
        self._settings = settings
        self._target = target
        self._agents = agents
        self._runner = runner
        self._workspace = workspace
        self._registry = registry
        self._history = history
        self._bugs = bug_tracker
        self._approver = approver
        self._app_version = app_version

    # ---- Flow -------------------------------------------------------------
    def run(self, stories: list[Story]) -> tuple[RunOutcome, dict] | None:
        self._workspace.reset()
        if not self._generate_tests(stories):
            return None
        outcome = self._stabilize()
        self._history.record(outcome.results)
        log.info("\n[Report] Reporter agent is summarising")
        summary = self._verified_summary(outcome)
        log.info("      %s", summary.get("summary", ""))
        return outcome, summary

    def _verified_summary(self, outcome: RunOutcome) -> dict:
        """The reporter writes the prose; its numbers are checked against the real results before anyone reads
        them. On a mismatch the real counts and a plain factual summary are used instead (never trust an
        agent's arithmetic in a report people act on)."""
        task = ReporterAgent.task_for(outcome)
        summary = self._agents.reporter.run(task)
        wrong = [c for c in quality_gates.check_report_summary(task, summary) if not c.passed]
        if not wrong:
            return summary
        for c in wrong:
            log.info("      [X] %s %s", c.name, c.detail)
        log.info("      Reporter output rejected; the report uses the real counts.")
        truth = quality_gates.report_truth(task)
        return {**truth, "summary": quality_gates.factual_summary(truth)}

    def _generate_tests(self, stories: list[Story]) -> bool:
        allowed = self._settings.allowed_paths("generator", self._target.name)
        for story in stories:
            log.info("\n[Generate] %s -> %s", story.id, story.target_file)
            output = self._agents.generator.generate(story, self._settings.paths.ui_tests)
            log.info("      %s test(s) generated", len(output.get("coverage", [])))
            checks = quality_gates.check_generated_tests(list(story.acceptance_criteria), output, allowed)
            if not self._gate(checks, "Add these tests?"):
                log.info("\nFlow stopped: tests generated for '%s' were not accepted.", story.id)
                return False
            for file in output["files"]:
                self._workspace.write(file["path"], file["content"], allowed)
        return True

    def _stabilize(self) -> RunOutcome:
        """Run -> analyse -> fix/file bug -> run again. Stops at the first round without code changes."""
        outcome = RunOutcome()
        handled: set[str] = set()
        healed_tests: set[str] = set()
        max_rounds = self._settings.pipeline.max_rounds

        for round_no in range(1, max_rounds + 1):
            outcome.rounds = round_no
            log.info("\n[Run %s/%s] %s runner", round_no, max_rounds, self._runner.name)
            outcome.results = self._runner.run(self._app_version)
            self._log_results(outcome.results)

            pending = [r for r in outcome.results if r.failed and r.failure.signature not in handled]
            if not pending:
                break

            groups = self._group_by_signature(pending)
            rules = {sig: self._rule_for(group) for sig, group in groups.items()}
            if FailureClass.ENVIRONMENT in rules.values():
                self._block_on_environment(groups, rules, outcome)
                break

            code_changed = False
            for signature, group in groups.items():
                handled.add(signature)
                code_changed |= self._handle_failure(group, rules[signature], outcome, healed_tests)
            if not code_changed:
                break

        for result in outcome.results:
            result.healed = result.test_id in healed_tests
        # Tests that pass in a later round (e.g. thanks to another fix) leave the open-issue list.
        still_failing = {r.display_name for r in outcome.results if r.failed}
        outcome.unresolved = [u for u in outcome.unresolved if u.test in still_failing]
        return outcome

    @staticmethod
    def _rule_for(group: list[TestResult]) -> FailureClass:
        """Rule class of a group. If even one test in the group shows an environment problem, the group is environment."""
        classes = [failure_rules.classify(r.failure) for r in group]
        return FailureClass.ENVIRONMENT if FailureClass.ENVIRONMENT in classes else classes[0]

    @staticmethod
    def _block_on_environment(groups: dict[str, list[TestResult]], rules: dict[str, FailureClass],
                              outcome: RunOutcome) -> None:
        """Nothing is evaluated while the environment is down: self-heal would break healthy tests, bugs would be wrong."""
        log.info("\n[Rule] Environment problem: site/browser unreachable. No self-heal, no bugs filed.")
        for signature, group in groups.items():
            env = rules[signature] is FailureClass.ENVIRONMENT
            reason = group[0].failure.summary if env else "not evaluated because of the environment problem"
            for r in group:
                outcome.unresolved.append(UnresolvedFailure(r.display_name, rules[signature], reason))
            if env:
                log.info("      %s: %s", group[0].display_name, reason)

    def _handle_failure(self, group: list[TestResult], rule: FailureClass, outcome: RunOutcome,
                        healed_tests: set[str]) -> bool:
        """Handles one failure group. Returns True when test code changed (a rerun is needed)."""
        sample = group[0]
        log.info("\n[Triage] %s (same failure in %s test(s)) | rule: %s", sample.display_name, len(group), rule.value)
        if not failure_rules.needs_agent(rule):
            log.info("      Test data problem: fix the data, not the code; left for human review")
            outcome.unresolved += [UnresolvedFailure(r.display_name, rule, sample.failure.summary) for r in group]
            return False

        page, snapshot = self._page_context(sample)
        raw_decision = self._agents.triage.classify(sample, snapshot, self._history.get(sample.test_id))
        decision = failure_rules.guard(rule, raw_decision, self._settings.pipeline.triage_min_confidence)
        log.info("      category=%s confidence=%.2f | %s", decision.category.value, decision.confidence, decision.evidence)

        if decision.category is TriageCategory.LOCATOR_CHANGED and page:
            heal = self._heal(sample, page, snapshot, group)
            if heal:
                outcome.heals.append(heal)
                healed_tests.update(heal.affected_tests)
                return True
            outcome.unresolved += [UnresolvedFailure(r.display_name, rule, "self-heal not applied") for r in group]
            return False

        if decision.category is TriageCategory.PRODUCT_BUG:
            record, created = self._bugs.report(sample, decision)
            (outcome.bugs if created else outcome.reused_bugs).append(record)
            log.info("\n[Bug] %s %s", record.key, "filed" if created else "already open, no new record")
            return False

        if decision.category is TriageCategory.FLAKY:
            log.info("      Flaky: will run again")
            return True

        log.info("      No verdict; left for human review")
        outcome.unresolved += [UnresolvedFailure(r.display_name, rule, decision.evidence) for r in group]
        return False

    def _heal(self, sample: TestResult, page: PageSpec, snapshot: str, group: list[TestResult]) -> AppliedHeal | None:
        if not snapshot:
            log.info("      No page HTML; self-heal impossible, left for human review")
            return None
        log.info("\n[Self-heal] %s in %s", sample.failure.locator, page.file)
        source = self._workspace.read(page.file)
        raw, proposal = self._agents.healer.propose(page.file, source, sample.failure.locator, snapshot)
        log.info("      %s -> %s | %s", proposal.old_locator, proposal.new_locator, proposal.rationale)
        if not proposal.is_actionable:
            return None
        allowed = self._settings.allowed_paths("healer", self._target.name)
        checks = quality_gates.check_heal_proposal(source, raw, snapshot, allowed, sample.visible_locators)
        if not self._gate(checks, "Apply this self-heal change?"):
            return None
        self._workspace.write(proposal.file, proposal.new_source, allowed)
        return AppliedHeal(proposal.file, proposal.old_locator, proposal.new_locator,
                           tuple(r.test_id for r in group))

    # ---- Helpers ---------------------------------------------------------
    def _page_context(self, result: TestResult) -> tuple[PageSpec | None, str]:
        """The page object and page HTML where the failure happened (for triage and self-heal).

        The DOM captured by the real runner at the moment of failure wins. With the static runner (local
        target) the application's HTML files are used.
        """
        locator = result.failure.locator if result.failure else None
        page = self._registry.find_by_locator(self._workspace.root, locator) if locator else None
        if result.dom_snapshot:
            return page, result.dom_snapshot
        if page and self._target.is_local:
            app_dir = self._target.local_app.version_dir(self._app_version or self._target.local_app.default_version)
            return page, PageRegistry.html_for(page, app_dir)
        return page, ""

    def _gate(self, checks: list[Check], question: str) -> bool:
        for c in checks:
            log.info("      %s %s %s", "[OK]" if c.passed else "[X] ", c.name, c.detail)
        if not all(c.passed for c in checks):
            log.info("      Automatic check failed; change not applied.")
            return False
        return self._approver.approve(question)

    @staticmethod
    def _group_by_signature(results: list[TestResult]) -> dict[str, list[TestResult]]:
        groups: dict[str, list[TestResult]] = {}
        for r in results:
            groups.setdefault(r.failure.signature, []).append(r)
        return groups

    @staticmethod
    def _log_results(results: list[TestResult]) -> None:
        for r in results:
            suffix = f"  -> {r.failure.summary}" if r.failure else ""
            log.info("      %-7s %s%s", r.status.value, r.display_name, suffix)

    # ---- Promotion ---------------------------------------------------------
    def promote(self) -> list[str]:
        """Moves approved changes (generated tests, self-heal fixes) to the real repo."""
        changed = self._workspace.changed_files(self._settings.promotable_paths(self._target.name))
        log.info("\n[Promote] %s file(s) in the workspace differ from the repo", len(changed))
        for rel in changed:
            log.info("      %s", rel)
        if not changed or not self._approver.approve("Promote these files to the real repo (ui-tests/)?"):
            return []
        self._workspace.promote(changed)
        if format_files(self._workspace.repo_root, changed):
            log.info("      Formatted with Prettier.")
        log.info("      Promoted. Review the changes with 'git diff' and commit.")
        return changed
