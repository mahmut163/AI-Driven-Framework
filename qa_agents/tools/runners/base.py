from __future__ import annotations

from typing import Protocol

from qa_agents.core.models import TestResult


class TestRunner(Protocol):
    __test__ = False

    name: str

    def run(self, app_version: str) -> list[TestResult]:
        """Runs every spec in the workspace and returns the results."""


class RunnerError(RuntimeError):
    """Raised when the runner cannot start the tests at all (missing install, compile error, ...)."""
