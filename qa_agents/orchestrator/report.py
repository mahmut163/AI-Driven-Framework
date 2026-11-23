"""Writes the run outcome to a Markdown report (plus a JSON twin)."""
from __future__ import annotations

import json
import time
from pathlib import Path

from qa_agents.core.contracts import stamp
from qa_agents.core.mask import mask, mask_data
from qa_agents.core.models import RunOutcome
from qa_agents.core.settings import ROOT


def write_markdown_report(folder: Path, outcome: RunOutcome, summary: dict, *, target: str,
                          app_version: str | None, runner: str, scenarios_dir: str) -> Path:
    """`scenarios_dir`: the target's scenario folder relative to the repo, for the bug lines' "steps" link."""
    bug_by_test = {b.test_id: b.key for b in outcome.bugs + outcome.reused_bugs}
    lines = [
        f"# Test report — {time.strftime('%Y-%m-%d %H:%M')}",
        "",
        f"Target: `{target}`" + (f" ({app_version})" if app_version else "")
        + f" · Runner: `{runner}` · Rounds: {outcome.rounds}",
        "",
        summary.get("summary", ""),
        "",
        "## Tests",
        "",
        "| Spec | Test | Project | Status | Notes |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in outcome.results:
        notes = []
        if r.healed:
            notes.append("self-heal")
        if r.logical_id in bug_by_test:
            notes.append(bug_by_test[r.logical_id])
        lines.append(f"| {r.spec} | {r.title} | {r.project or '-'} | {r.status.value} | {', '.join(notes)} |")

    if outcome.heals:
        lines += ["", "## Applied self-heal fixes (human-approved)", "",
                  "| File | Old | New | Affected tests |", "| --- | --- | --- | --- |"]
        lines += [f"| {h.file} | `{h.old_locator}` | `{h.new_locator}` | {len(h.affected_tests)} |" for h in outcome.heals]

    if outcome.bugs or outcome.reused_bugs:
        lines += ["", "## Bug records", ""]
        lines += [f"- **{b.key}** (new): {b.title} — {b.summary}" + _evidence(b.evidence_dir)
                  + (f" · steps: `{scenarios_dir}/{b.scenario}.md`" if b.scenario else "")
                  for b in outcome.bugs]
        lines += [f"- **{b.key}** (already open): {b.title} — {b.summary}" for b in outcome.reused_bugs]

    if outcome.unresolved:
        lines += ["", "## Failures that need human review", "",
                  "Not fixed automatically and no bug filed (environment, test data or unclear case).", "",
                  "| Test | Class | Reason |", "| --- | --- | --- |"]
        lines += [f"| {u.test} | {u.failure_class.value} | {u.reason} |" for u in outcome.unresolved]

    if outcome.findings:
        lines += ["", "## Findings (non-failing, check manually)", "",
                  "JS errors and 5xx responses seen on the page. If one is a real problem, file a bug for it.", ""]
        lines += [f"- {finding} — _{test}_" for test, finding in outcome.findings]

    folder.mkdir(parents=True, exist_ok=True)
    stem = f"report_{target}_{time.strftime('%Y%m%d_%H%M%S')}"
    path = folder / f"{stem}.md"
    path.write_text(mask("\n".join(lines)) + "\n", encoding="utf-8")
    (folder / f"{stem}.json").write_text(
        json.dumps(mask_data(_summary_json(outcome, summary, target, app_version, runner)), indent=2,
                   ensure_ascii=False), encoding="utf-8")
    return path


def _evidence(evidence_dir: str) -> str:
    """Repo-relative evidence path."""
    if not evidence_dir:
        return ""
    try:
        return f" · evidence: `{Path(evidence_dir).resolve().relative_to(ROOT).as_posix()}`"
    except ValueError:
        return f" · evidence: `{evidence_dir}`"


def _summary_json(outcome: RunOutcome, summary: dict, target: str, app_version: str | None, runner: str) -> dict:
    """Machine-readable report (CI dashboards, trends). Same data as the Markdown."""
    return stamp({
        "target": target,
        "appVersion": app_version,
        "runner": runner,
        "rounds": outcome.rounds,
        "summary": summary.get("summary", ""),
        "environmentDown": outcome.environment_down,
        "tests": [r.to_report_item() for r in outcome.results],
        "heals": [{"file": h.file, "old": h.old_locator, "new": h.new_locator} for h in outcome.heals],
        "bugs": [{"key": b.key, "new": True, "evidence": b.evidence_dir} for b in outcome.bugs]
                + [{"key": b.key, "new": False} for b in outcome.reused_bugs],
        "unresolved": [{"test": u.test, "class": u.failure_class.value, "reason": u.reason}
                       for u in outcome.unresolved],
        "findings": [{"test": t, "finding": f} for t, f in outcome.findings],
    }, kind="run-report", producer="orchestrator")
