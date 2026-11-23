"""Header stamped on every agent/pipeline output written to disk.

Every JSON output carries `schemaVersion`, `producer` and `generatedAt`: who produced the file, in which
format version and when. The version is bumped when the format changes, so readers can recognise old files.
"""
from __future__ import annotations

from datetime import datetime, timezone

SCHEMA_PREFIX = "aqd"


def schema_version(kind: str, version: int = 1) -> str:
    return f"{SCHEMA_PREFIX}-{kind}/v{version}"


def stamp(doc: dict, *, kind: str, producer: str, version: int = 1) -> dict:
    """Prepends the header fields to the document (the document's own fields are kept)."""
    return {
        "schemaVersion": schema_version(kind, version),
        "producer": producer,
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        **doc,
    }
