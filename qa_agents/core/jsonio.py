"""JSON helpers."""
from __future__ import annotations

import json
import re
from pathlib import Path

_FENCED_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.S)


def parse_model_json(raw: str) -> dict:
    """Extracts the JSON object from a model answer (``` fences and surrounding text included)."""
    text = raw.strip()
    fenced = _FENCED_RE.search(text)
    if fenced:
        text = fenced.group(1)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("No JSON object found in the model output")
    return json.loads(text[start:end + 1])


def read_jsonl(path: Path) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
