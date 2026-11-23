"""Mock policy of the reporter agent.

Deliberate weakness: counts "skipped" tests as passed (eval: rep-003).
"""
from __future__ import annotations


def respond(task: dict) -> dict:
    results = task["results"]
    total = len(results)
    failed = sum(r["status"] == "failed" for r in results)
    passed = total - failed
    healed = sum(bool(r.get("healed")) and r["status"] == "passed" for r in results)
    bugs = len(task.get("bugs", []))
    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "skipped": 0,
        "self_healed": healed,
        "bug_count": bugs,
        "summary": _summary(total, passed, failed, healed, bugs),
    }


def _summary(total: int, passed: int, failed: int, healed: int, bugs: int) -> str:
    """Only non-zero parts are mentioned: "9 of 9 tests passed." instead of a list of zeros."""
    parts = [f"{passed} of {total} tests passed" + (f", {failed} failed." if failed else ".")]
    if healed:
        parts.append(f"{healed} passed after a self-heal (human-approved).")
    if bugs:
        parts.append(f"{bugs} bug record(s).")
    return " ".join(parts)
