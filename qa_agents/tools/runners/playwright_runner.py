"""Real browser runner: turns `npx playwright test` output into a list of TestResult."""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
from pathlib import Path

from qa_agents.core.locators import CSS, TEST_ID, Locator
from qa_agents.core.mask import mask
from qa_agents.core.models import Attachment, TestResult, TestStatus
from qa_agents.core.settings import ROOT, Settings, Target
from qa_agents.tools.runners.base import RunnerError
from qa_agents.tools.runners.error_parser import parse_failure, strip_ansi
from qa_agents.tools.workspace import Workspace

DOM_SNAPSHOT_ATTACHMENT = "dom-snapshot"  # must match ui-tests/shared/test-base.ts
VISIBLE_ELEMENTS_ATTACHMENT = "visible-elements"  # must match ui-tests/shared/test-base.ts
FINDING_ANNOTATION = "finding"  # must match ui-tests/shared/test-base.ts
UNANSWERED_ANNOTATION = "unanswered-api-request"  # must match ui-tests/shared/test-base.ts
RUN_ARCHIVE_REPORTER = "./test-support/shared/reporters/run-archive.reporter.ts"  # run archive for metrics

_STATUS_MAP = {
    "expected": TestStatus.PASSED,
    "flaky": TestStatus.PASSED,
    "skipped": TestStatus.SKIPPED,
    "unexpected": TestStatus.FAILED,
}


class PlaywrightRunner:
    name = "playwright"

    def __init__(self, settings: Settings, workspace: Workspace, target: Target, *, headed: bool = False,
                 slow_mo_ms: int = 0, tag: str | None = None, browsers: list[str] | None = None,
                 environment: str | None = None) -> None:
        self._settings = settings
        self._workspace = workspace
        self._target = target
        self._headed = headed
        self._slow_mo_ms = slow_mo_ms
        self._tag = tag
        self._browsers = browsers or settings.browsers
        self._environment = environment

    def run(self, app_version: str | None) -> list[TestResult]:
        if not (ROOT / "node_modules").exists():
            raise RunnerError("Playwright is not installed. Run these in the project folder:\n"
                              "  npm install\n  npx playwright install chromium")
        reports = self._settings.paths.reports
        env = dict(
            os.environ,
            QA_TARGET=self._target.name,
            QA_TEST_DIR=str(self._workspace.specs_dir(self._target.name)),
            QA_SETUP_DIR=str(self._workspace.setup_dir(self._target.name)),
            QA_BROWSERS=",".join(self._browsers),
            QA_PYTHON=sys.executable,
            QA_SLOW_MO=str(self._slow_mo_ms),
            QA_TEST_TIMEOUT=str(self._settings.runner.test_timeout_for(self._slow_mo_ms)),
            QA_RUN_SOURCE="pipeline",  # code changes between rounds, so metrics must not count these as flaky
            PLAYWRIGHT_JUNIT_OUTPUT_NAME=str(reports / f"junit-{self._target.name}.xml"),
            PLAYWRIGHT_HTML_OPEN="never",
            PLAYWRIGHT_HTML_OUTPUT_DIR=str(self._settings.paths.html_report / self._target.name),
        )
        if app_version:
            env["QA_APP_VERSION"] = app_version
        if self._environment:
            env["QA_ENV"] = self._environment
        command = ["npx", "playwright", "test", f"--reporter=json,junit,html,{RUN_ARCHIVE_REPORTER}"]
        if self._headed:
            command.append("--headed")
        if self._tag:
            command += ["--grep", f"@{self._tag}"]
        proc = subprocess.run(" ".join(command), cwd=ROOT, env=env, shell=True, capture_output=True,
                              text=True, encoding="utf-8", errors="replace")
        return parse_json_report(proc.stdout, proc.stderr)


def _dom_snapshot(run: dict) -> str | None:
    for attachment in run.get("attachments", []):
        if attachment.get("name") == DOM_SNAPSHOT_ATTACHMENT and attachment.get("body"):
            return base64.b64decode(attachment["body"]).decode("utf-8", "replace")
    return None


def _visible_locators(run: dict) -> frozenset[Locator] | None:
    for attachment in run.get("attachments", []):
        if attachment.get("name") == VISIBLE_ELEMENTS_ATTACHMENT and attachment.get("body"):
            items = json.loads(base64.b64decode(attachment["body"]).decode("utf-8", "replace"))
            found = {Locator(CSS, f"#{i['id']}") for i in items if i.get("id")}
            found |= {Locator(TEST_ID, i["testId"]) for i in items if i.get("testId")}
            return frozenset(found)
    return None


def _attachments(run: dict) -> tuple[Attachment, ...]:
    """Attachments saved as files (trace, screenshot, video, error-context); inline ones excluded."""
    return tuple(Attachment(a.get("name", ""), a["path"], a.get("contentType", ""))
                 for a in run.get("attachments", []) if a.get("path"))


def _annotations(test: dict, kind: str) -> tuple[str, ...]:
    notes = list(test.get("annotations", []))
    for run in test.get("results", []):
        notes += run.get("annotations", [])
    found = [mask(str(n.get("description", ""))) for n in notes if n.get("type") == kind]
    return tuple(dict.fromkeys(f for f in found if f))  # deduplicate, keeping order


def _findings(test: dict) -> tuple[str, ...]:
    return _annotations(test, FINDING_ANNOTATION)


def parse_json_report(stdout: str, stderr: str = "") -> list[TestResult]:
    start = stdout.find("{")
    if start == -1:
        raise RunnerError("Could not read Playwright JSON output.\n" + strip_ansi(stderr or stdout)[-2000:])
    # raw_decode: other reporters may print lines after the JSON.
    report, _ = json.JSONDecoder().raw_decode(stdout[start:])
    results: list[TestResult] = []

    def walk(suite: dict, spec_file: str) -> None:
        spec_file = Path(suite.get("file", spec_file)).name
        for spec in suite.get("specs", []):
            for test in spec.get("tests", []):
                status = _STATUS_MAP.get(test.get("status"), TestStatus.FAILED)
                failure, snapshot, files, visible = None, None, (), None
                if status is TestStatus.FAILED:
                    last_run = (test.get("results") or [{}])[-1]
                    message = (last_run.get("error") or {}).get("message", "")
                    # The API did not answer while the test waited: say so first, so the failure is classified as
                    # an environment problem (core/failure_rules) instead of a broken locator.
                    unanswered = _annotations(test, UNANSWERED_ANNOTATION)
                    if unanswered:
                        message = "".join(f"API did not answer: {u}\n" for u in unanswered) + message
                    failure = parse_failure(message)
                    snapshot = _dom_snapshot(last_run)
                    files = _attachments(last_run)
                    visible = _visible_locators(last_run)
                results.append(TestResult(spec_file, spec["title"], status, failure, dom_snapshot=snapshot,
                                          project=test.get("projectName"), attachments=files,
                                          findings=_findings(test), visible_locators=visible))
        for child in suite.get("suites", []):
            walk(child, spec_file)

    for suite in report.get("suites", []):
        walk(suite, "")
    if not results and report.get("errors"):
        messages = "\n".join(strip_ansi(e.get("message", "")) for e in report["errors"])
        raise RunnerError("Playwright could not start the tests:\n" + messages[-2000:])
    return results
