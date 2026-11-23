"""Formats promoted TypeScript files with the project's Prettier settings.

Agent-written code does not know formatting rules such as line length; without formatting after promotion
`npm run format:check` turns red in CI. Silently skipped when Prettier is not installed.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

_FORMATTABLE = (".ts", ".json", ".md")


def format_files(root: Path, rel_paths: list[str]) -> bool:
    files = [p for p in rel_paths if p.endswith(_FORMATTABLE)]
    prettier = root / "node_modules" / ".bin" / "prettier"
    if not files or not (prettier.exists() or prettier.with_suffix(".cmd").exists()):
        return False
    proc = subprocess.run(" ".join(["npx", "prettier", "--write", *files]), cwd=root, shell=True,
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    return proc.returncode == 0
