"""The copy of the repo agents work on. Agents can write files only through this class.

Flow: reset() copies ui-tests/ -> agents work on the copy -> after human approval promote() moves only
changes inside allowed folders to the real repo.
"""
from __future__ import annotations

import shutil
from pathlib import Path


class WriteNotAllowed(PermissionError):
    pass


class Workspace:
    def __init__(self, root: Path, ui_tests: Path) -> None:
        self.root = root
        self._ui_tests = ui_tests
        self._repo_root = ui_tests.parent

    def reset(self) -> None:
        """Creates a clean copy of the real ui-tests/ folder; the real repo never changes."""
        shutil.rmtree(self.root, ignore_errors=True)
        shutil.copytree(self._ui_tests, self.root / self._ui_tests.name)

    def specs_dir(self, target: str) -> Path:
        return self.root / self._ui_tests.name / target / "specs"

    def setup_dir(self, target: str) -> Path:
        return self.root / self._ui_tests.name / target / "setup"

    def path(self, rel_path: str) -> Path:
        target = (self.root / rel_path).resolve()
        if self.root.resolve() not in target.parents:
            raise WriteNotAllowed(f"{rel_path} escapes the workspace")
        return target

    def read(self, rel_path: str) -> str:
        return self.path(rel_path).read_text(encoding="utf-8")

    def write(self, rel_path: str, content: str, allowed_prefixes: list[str]) -> Path:
        target = self.path(rel_path)
        # Check the resolved path, not the text prefix: "ui-tests/x/specs/../../escape.ts" leaves the allowed folder.
        allowed_dirs = [(self.root / prefix).resolve() for prefix in allowed_prefixes]
        if not any(directory in target.parents for directory in allowed_dirs):
            raise WriteNotAllowed(f"{rel_path} is outside the allowed folders: {allowed_prefixes}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target

    # ---- Repoya aktarma -----------------------------------------------------
    def changed_files(self, prefixes: list[str]) -> list[str]:
        """Files in allowed folders that differ between the workspace and the repo (new or changed)."""
        changed = []
        for prefix in prefixes:
            folder = self.root / prefix
            if not folder.is_dir():
                continue
            for file in sorted(p for p in folder.rglob("*") if p.is_file() and p.name != ".gitkeep"):
                rel = file.relative_to(self.root).as_posix()
                repo_file = self._repo_root / rel
                if not repo_file.exists() or repo_file.read_bytes() != file.read_bytes():
                    changed.append(rel)
        return changed

    @property
    def repo_root(self) -> Path:
        return self._repo_root

    def promote(self, rel_paths: list[str]) -> None:
        """Copies the selected files to the real repo."""
        for rel in rel_paths:
            destination = self._repo_root / rel
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(self.path(rel), destination)
