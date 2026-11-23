"""Bug records. A second record is never opened for the same root cause (fingerprint deduplication).

Demo: records live in output/state/<target>/bugs.jsonl. In a real project you write a class that implements the
`BugTracker` interface against the Jira/Azure DevOps API; the pipeline does not change.
"""
from __future__ import annotations

import hashlib
import time
from dataclasses import asdict
from pathlib import Path
from typing import Callable, Protocol

from qa_agents.core.jsonio import append_jsonl, read_jsonl
from qa_agents.core.mask import mask
from qa_agents.core.models import BugRecord, TestResult, TriageDecision
from qa_agents.core.scenarios import Scenario
from qa_agents.tools.evidence import EvidencePackager


class BugTracker(Protocol):
    def report(self, result: TestResult, decision: TriageDecision) -> tuple[BugRecord, bool]:
        """Returns (record, is_new)."""


def fingerprint(result: TestResult) -> str:
    """Same test + same root cause = same bug (regardless of the browser it was seen in)."""
    basis = f"{result.logical_id}|{result.failure.signature if result.failure else ''}"
    return hashlib.sha1(basis.encode("utf-8")).hexdigest()[:12]


class FileBugTracker:
    def __init__(self, path: Path, project_key: str, evidence: EvidencePackager | None = None,
                 scenario_for: Callable[[str], Scenario | None] | None = None) -> None:
        self._path = path
        self._project_key = project_key
        self._evidence = evidence
        self._scenario_for = scenario_for  # test title -> its manual scenario (reproduction steps for the bug)

    def _records(self) -> list[BugRecord]:
        return [BugRecord(**r) for r in read_jsonl(self._path)] if self._path.exists() else []

    def report(self, result: TestResult, decision: TriageDecision) -> tuple[BugRecord, bool]:
        records = self._records()
        fp = fingerprint(result)
        existing = next((r for r in records if r.fingerprint == fp), None)
        if existing:
            return existing, False
        key = f"{self._project_key}-{101 + len(records)}"
        scenario = self._scenario_for(result.title) if self._scenario_for else None
        evidence_dir = (self._evidence.package(key, result, {"triage": decision.evidence}, scenario)
                        if self._evidence else None)
        record = BugRecord(
            key=key,
            fingerprint=fp,
            title=f"{result.title} fails",
            test_id=result.logical_id,
            summary=mask(result.failure.summary if result.failure else ""),
            evidence=mask(decision.evidence),
            created_at=time.strftime("%Y-%m-%d %H:%M:%S"),
            evidence_dir=str(evidence_dir) if evidence_dir else "",
            scenario=scenario.id if scenario else "",
        )
        append_jsonl(self._path, asdict(record))
        return record, True
