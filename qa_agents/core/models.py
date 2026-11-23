"""Typed data models that flow through the pipeline."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from qa_agents.core.locators import Locator


class TestStatus(str, Enum):
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"


class FailureKind(str, Enum):
    ELEMENT_MISSING = "element_missing"   # the locator matches no element
    VALUE_MISMATCH = "value_mismatch"     # element exists but its text/value differs
    TIMEOUT = "timeout"                   # the test hit its time limit
    OTHER = "other"


class FailureClass(str, Enum):
    """Rule-based first-pass classification (qa_agents/core/failure_rules.py)."""
    ENVIRONMENT = "environment"
    TEST_DATA = "test_data"
    LOCATOR = "locator"
    APP_BUG = "app_bug"
    UNKNOWN = "unknown"


class TriageCategory(str, Enum):
    LOCATOR_CHANGED = "locator_changed"
    PRODUCT_BUG = "product_bug"
    FLAKY = "flaky"
    UNKNOWN = "unknown"

    @classmethod
    def parse(cls, value: object) -> "TriageCategory":
        try:
            return cls(value)
        except ValueError:
            return cls.UNKNOWN


@dataclass(frozen=True)
class Failure:
    kind: FailureKind
    summary: str
    locator: Locator | None = None
    expected: str | None = None
    actual: str | None = None
    raw: str = ""

    @property
    def signature(self) -> str:
        """Key used to group failures with the same root cause."""
        if self.kind in (FailureKind.ELEMENT_MISSING, FailureKind.VALUE_MISMATCH):
            return "|".join([self.kind.value, str(self.locator), self.expected or "", self.actual or ""])
        return f"{self.kind.value}|{self.summary}"


@dataclass(frozen=True)
class Attachment:
    """A file Playwright recorded for a test (trace, screenshot, video, error-context)."""
    name: str
    path: str
    content_type: str = ""


@dataclass
class TestResult:
    __test__ = False  # keep pytest from collecting this class

    spec: str
    title: str
    status: TestStatus
    failure: Failure | None = None
    healed: bool = False
    dom_snapshot: str | None = field(default=None, repr=False)  # page HTML at the moment of failure (real runner)
    project: str | None = None  # Playwright projesi: setup / chromium / firefox / webkit
    attachments: tuple[Attachment, ...] = ()  # the evidence package is built from these
    findings: tuple[str, ...] = ()  # non-failing findings (JS errors, 5xx responses...)
    visible_locators: frozenset[Locator] | None = None  # elements visible at the moment of failure (None: unknown)

    @property
    def logical_id(self) -> str:
        """Browser-independent identity (used to deduplicate bugs)."""
        return f"{self.spec}::{self.title}"

    @property
    def test_id(self) -> str:
        """Browser-specific identity (used for test history)."""
        return f"{self.logical_id} [{self.project}]" if self.project else self.logical_id

    @property
    def display_name(self) -> str:
        return f"[{self.project}] {self.title}" if self.project else self.title

    @property
    def failed(self) -> bool:
        return self.status is TestStatus.FAILED

    def to_report_item(self) -> dict:
        item = {"test": self.display_name, "status": self.status.value, "healed": self.healed}
        if self.failure:
            item["error"] = self.failure.summary
        return item


@dataclass(frozen=True)
class TriageDecision:
    category: TriageCategory
    evidence: str
    confidence: float

    @classmethod
    def from_output(cls, out: dict) -> "TriageDecision":
        try:
            confidence = float(out.get("confidence", 0.0))
        except (TypeError, ValueError):
            confidence = 0.0
        return cls(TriageCategory.parse(out.get("category")), str(out.get("evidence", "")), confidence)


@dataclass(frozen=True)
class HealProposal:
    file: str | None
    old_locator: str
    new_locator: str | None
    new_source: str | None
    rationale: str

    @classmethod
    def from_output(cls, out: dict) -> "HealProposal":
        return cls(out.get("changed_file"), out.get("old_locator", ""), out.get("new_locator"),
                   out.get("new_source"), out.get("rationale", ""))

    @property
    def is_actionable(self) -> bool:
        return bool(self.file and self.new_locator and self.new_source)


@dataclass(frozen=True)
class AppliedHeal:
    file: str
    old_locator: str
    new_locator: str
    affected_tests: tuple[str, ...]


@dataclass(frozen=True)
class BugRecord:
    key: str
    fingerprint: str
    title: str
    test_id: str
    summary: str
    evidence: str
    created_at: str
    evidence_dir: str = ""  # folder holding the trace/screenshot/video copies
    scenario: str = ""      # id of the manual scenario (test-design/<target>/scenarios/<ID>.md) behind the failing test


@dataclass(frozen=True)
class UnresolvedFailure:
    """A failure not resolved automatically: environment, test data, or needs human review."""
    test: str
    failure_class: FailureClass
    reason: str


@dataclass(frozen=True)
class Story:
    id: str
    target: str
    story: str
    acceptance_criteria: tuple[str, ...]
    target_file: str
    suite: str = ""  # test.describe name of the generated spec (default: the target's login/flow suite)

    def to_task(self, project_context: str = "") -> dict:
        return {"target": self.target, "story_id": self.id, "story": self.story, "suite": self.suite,
                "acceptance_criteria": list(self.acceptance_criteria), "target_file": self.target_file,
                "project_context": project_context}

    @classmethod
    def load(cls, path: Path, target: str) -> "Story":
        raw = json.loads(path.read_text(encoding="utf-8"))
        return cls(path.stem, target, raw["story"], tuple(raw["acceptance_criteria"]), raw["target_file"],
                   raw.get("suite", ""))

    @classmethod
    def load_all(cls, folder: Path, target: str) -> dict[str, "Story"]:
        """Every story in a target's story folder (settings.paths.stories(target))."""
        return {p.stem: cls.load(p, target) for p in sorted(folder.glob("*.json"))}


@dataclass
class RunOutcome:
    results: list[TestResult] = field(default_factory=list)
    heals: list[AppliedHeal] = field(default_factory=list)
    bugs: list[BugRecord] = field(default_factory=list)
    reused_bugs: list[BugRecord] = field(default_factory=list)
    unresolved: list[UnresolvedFailure] = field(default_factory=list)
    rounds: int = 0

    @property
    def environment_down(self) -> bool:
        return any(u.failure_class is FailureClass.ENVIRONMENT for u in self.unresolved)

    @property
    def findings(self) -> list[tuple[str, str]]:
        """(test, finding) pairs; each finding is listed once."""
        seen: dict[str, str] = {}
        for r in self.results:
            for f in r.findings:
                seen.setdefault(f, r.display_name)
        return [(test, f) for f, test in seen.items()]
