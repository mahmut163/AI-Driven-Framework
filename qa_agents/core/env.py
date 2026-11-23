"""Loads the project's .env file into the environment (no third-party package).

Secrets and account details (test accounts, ANTHROPIC_API_KEY) live in .env, which is git-ignored;
.env.example lists every variable. A variable that is already set (CI credentials, the shell) wins over .env.
"""
from __future__ import annotations

import os
from pathlib import Path


def parse(text: str) -> dict[str, str]:
    """KEY=VALUE lines; blank lines and # comments are skipped; one pair of surrounding quotes is removed."""
    values: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip().removeprefix("export ").strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[key] = value
    return values


def load_env_file(path: Path) -> None:
    if not path.is_file():
        return
    for key, value in parse(path.read_text(encoding="utf-8")).items():
        os.environ.setdefault(key, value)
