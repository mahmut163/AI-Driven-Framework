"""Evidence package per bug.

When a bug is filed, the files Playwright produced for that test (trace, screenshot, video, error-context)
are COPIED to <evidence>/<BUG-KEY>/ and a manifest is written. So:
  - the bug keeps its evidence even when test-results/ is wiped by the next run (output/test-results/),
  - a single folder can be attached to the bug record (Jira etc.).
Text files and the manifest are masked before they are written.
Note: trace.zip is binary and copied as is; it can contain auth headers. Clean it before sharing externally.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from qa_agents.core.contracts import stamp
from qa_agents.core.mask import mask, mask_data
from qa_agents.core.models import TestResult
from qa_agents.core.scenarios import Scenario, to_markdown

_TEXT_SUFFIXES = {".md", ".txt", ".log", ".json"}


class EvidencePackager:
    def __init__(self, root: Path) -> None:
        self._root = root

    def package(self, key: str, result: TestResult, extra: dict | None = None,
                scenario: Scenario | None = None) -> Path:
        folder = self._root / key
        folder.mkdir(parents=True, exist_ok=True)
        copied = [self._copy(Path(a.path), folder, a.name) for a in result.attachments if a.path]
        if scenario:  # manual reproduction steps travel with the bug
            (folder / "scenario.md").write_text(mask(to_markdown(scenario)), encoding="utf-8")
            copied.append("scenario.md")
        manifest = stamp({
            "bug": key,
            "test": result.logical_id,
            "project": result.project,
            "error": result.failure.summary if result.failure else "",
            "scenario": scenario.id if scenario else None,
            "files": [c for c in copied if c],
            **(extra or {}),
        }, kind="evidence", producer="evidence-packager")
        (folder / "manifest.json").write_text(json.dumps(mask_data(manifest), indent=2, ensure_ascii=False),
                                              encoding="utf-8")
        return folder

    @staticmethod
    def _copy(src: Path, folder: Path, name: str) -> str | None:
        if not src.is_file():
            return None
        dest = folder / src.name
        if dest.exists():  # do not overwrite two attachments with the same name (e.g. two screenshots)
            dest = folder / f"{name}-{src.name}"
        if src.suffix in _TEXT_SUFFIXES:
            dest.write_text(mask(src.read_text(encoding="utf-8", errors="replace")), encoding="utf-8")
        else:
            shutil.copy2(src, dest)
        return dest.name
