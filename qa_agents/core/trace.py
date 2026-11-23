"""Input/output log of every agent call. Error analysis starts here."""
from __future__ import annotations

import time
from pathlib import Path

from qa_agents.core.contracts import schema_version
from qa_agents.core.jsonio import append_jsonl
from qa_agents.core.mask import mask, mask_data


class Tracer:
    def __init__(self, folder: Path, run_name: str) -> None:
        self.path = folder / f"{run_name}_{time.strftime('%Y%m%d_%H%M%S')}.jsonl"

    def log(self, *, agent: str, prompt_version: str, task: dict, raw: str, output: dict, duration_ms: int) -> None:
        # Input/output is masked: a token in an error message or the DOM never reaches the trace.
        append_jsonl(self.path, {
            "schemaVersion": schema_version("trace"),
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "agent": agent,
            "prompt_version": prompt_version,
            "input": mask_data(task),
            "raw_output": mask(raw),
            "output": mask_data(output),
            "duration_ms": duration_ms,
        })


class NullTracer:
    """For cases where no trace is wanted (unit tests)."""

    path = None

    def log(self, **_: object) -> None:
        pass
