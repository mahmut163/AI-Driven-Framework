"""Static runner: checks, without a browser, whether the locators the tests use exist on the pages.

Catches : removed / renamed elements
Misses  : miscalculated values, timing issues, JavaScript behaviour, dependencies between tests
Works only for local targets (we need the page HTML). It is for fast feedback; real verification is
done by PlaywrightRunner.
"""
from __future__ import annotations

import re
from pathlib import Path

from qa_agents.core import dom
from qa_agents.core.locators import Locator
from qa_agents.core.models import Failure, FailureKind, TestResult, TestStatus
from qa_agents.core.settings import Target
from qa_agents.tools.page_registry import PageRegistry
from qa_agents.tools.runners.base import RunnerError
from qa_agents.tools.runners.ts_parser import ModelLibrary, parse_page_object, parse_spec
from qa_agents.tools.workspace import Workspace


class StaticRunner:
    name = "static"

    def __init__(self, workspace: Workspace, registry: PageRegistry, target: Target, *, tag: str | None = None) -> None:
        if not target.is_local:
            raise RunnerError(f"The static runner works only for local targets; use --runner playwright "
                              f"for '{target.name}'.")
        self._workspace = workspace
        self._registry = registry
        self._target = target
        self._tag = f"@{tag}" if tag else None
        self._usage_re = re.compile(rf"\b({'|'.join(registry.fixtures)})\.(\w+)(?:\.(\w+))?")

    def run(self, app_version: str | None) -> list[TestResult]:
        app_dir = self._target.local_app.version_dir(app_version or self._target.local_app.default_version)
        library: ModelLibrary = {c.name: parse_page_object(self._workspace.read(c.file)) for c in self._registry.components}
        models, htmls = {}, {}
        for spec in self._registry.pages:
            models[spec.fixture] = parse_page_object(self._workspace.read(spec.file))
            htmls[spec.fixture] = PageRegistry.html_for(spec, app_dir)

        results = []
        for spec_file in self._spec_files():
            for test in parse_spec(spec_file.read_text(encoding="utf-8")):
                if self._tag and self._tag not in test.tags:
                    continue
                missing = self._first_missing_locator(test.body, models, htmls, library)
                failure = (Failure(FailureKind.ELEMENT_MISSING, f"Error: {missing} not found (static check)", missing)
                           if missing else None)
                status = TestStatus.FAILED if failure else TestStatus.PASSED
                results.append(TestResult(spec_file.name, test.title, status, failure))
        return results

    def _spec_files(self) -> list[Path]:
        target = self._target.name
        return (sorted(self._workspace.setup_dir(target).glob("*.setup.ts"))
                + sorted(self._workspace.specs_dir(target).glob("*.spec.ts")))

    def _first_missing_locator(self, body: str, models: dict, htmls: dict, library: ModelLibrary) -> Locator | None:
        for fixture, member, sub in self._usage_re.findall(body):
            for locator in models[fixture].locators_used_by(member, sub or None, library):
                if not dom.exists(htmls[fixture], locator):
                    return locator
        return None
