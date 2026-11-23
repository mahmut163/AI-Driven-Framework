"""Past results of tests. The triage agent bases its "flaky" verdict on this real data."""
from __future__ import annotations

import json
from pathlib import Path

from qa_agents.core.models import TestResult


class TestHistory:
    __test__ = False

    def __init__(self, path: Path, max_entries: int) -> None:
        self._path = path
        self._max = max_entries
        self._data: dict[str, list[str]] = (
            json.loads(path.read_text(encoding="utf-8")) if path.exists() else {})

    def get(self, test_id: str) -> list[str]:
        return list(self._data.get(test_id, []))

    def record(self, results: list[TestResult]) -> None:
        for r in results:
            entries = self._data.setdefault(r.test_id, [])
            entries.append(r.status.value)
            del entries[:-self._max]
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(json.dumps(self._data, ensure_ascii=False, indent=2), encoding="utf-8")
