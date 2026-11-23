"""Quality metrics from the run archive (output/reports/runs/<target>/*.json).

    python -m qa_agents.cli.metrics                       # default target, last N runs (config: artifacts.metrics_window)
    python -m qa_agents.cli.metrics --target toolshop --window 20
    python -m qa_agents.cli.metrics --include-pipeline     # also include agent pipeline rounds

By default only CI/manual runs count. Code changes between agent pipeline rounds (self-heal); including those
rounds would make fixed tests look "flaky".

Output: output/reports/metrics_<target>.md (+ .json). Computed:
  - Pass rate and duration per run (trend)
  - Flaky tests: passed on retry in the same run, or sometimes pass and sometimes fail across recent runs
  - Always-failing tests (red in every recent run)
  - Slowest tests (average duration)
  - Most frequent findings (non-failing JS errors / 5xx)
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_agents.core.contracts import stamp
from qa_agents.core.settings import Settings

PASSED = {"expected"}
FAILED = {"unexpected"}
TOP_N = 10


@dataclass
class TestStats:
    title: str
    project: str
    file: str
    outcomes: list[str] = field(default_factory=list)  # in run order: expected / unexpected / flaky / skipped
    durations: list[int] = field(default_factory=list)

    @property
    def executed(self) -> list[str]:
        return [o for o in self.outcomes if o != "skipped"]

    @property
    def is_flaky(self) -> bool:
        ran = self.executed
        return "flaky" in ran or (any(o in PASSED for o in ran) and any(o in FAILED for o in ran))

    @property
    def always_failing(self) -> bool:
        ran = self.executed
        return bool(ran) and all(o in FAILED for o in ran)

    @property
    def avg_ms(self) -> float:
        return sum(self.durations) / len(self.durations) if self.durations else 0.0


def load_runs(folder: Path, window: int, include_pipeline: bool = False) -> list[dict]:
    runs = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(folder.glob("*.json"))]
    if not include_pipeline:
        runs = [r for r in runs if r.get("source", "direct") != "pipeline"]
    return runs[-window:]


def compute(runs: list[dict]) -> dict:
    stats: dict[str, TestStats] = {}
    trend, findings = [], Counter()
    for run in runs:
        tests = run.get("tests", [])
        executed = [t for t in tests if t.get("outcome") != "skipped"]
        passed = sum(t.get("outcome") in PASSED | {"flaky"} for t in executed)
        trend.append({"run": run.get("runId"), "startedAt": run.get("startedAt"), "tests": len(executed),
                      "passRate": round(passed / len(executed), 3) if executed else None,
                      "durationS": round(run.get("durationMs", 0) / 1000, 1)})
        for t in tests:
            s = stats.setdefault(t["id"], TestStats(t["title"], t.get("project", ""), t.get("file", "")))
            s.outcomes.append(t.get("outcome", "skipped"))
            s.durations += [a["ms"] for a in t.get("attempts", []) if a.get("status") != "skipped"]
            findings.update(t.get("findings", []))

    def row(s: TestStats) -> dict:
        return {"test": s.title, "project": s.project, "file": s.file, "history": s.outcomes,
                "avgMs": round(s.avg_ms)}

    return {
        "runs": len(runs),
        "trend": trend,
        "flaky": [row(s) for s in stats.values() if s.is_flaky],
        "alwaysFailing": [row(s) for s in stats.values() if s.always_failing],
        "slowest": [row(s) for s in sorted(stats.values(), key=lambda s: s.avg_ms, reverse=True)[:TOP_N]],
        "topFindings": [{"finding": f, "count": c} for f, c in findings.most_common(TOP_N)],
    }


def to_markdown(target: str, m: dict) -> str:
    symbol = {"expected": "✓", "unexpected": "✗", "flaky": "~", "skipped": "-"}
    history = lambda h: " ".join(symbol.get(o, "?") for o in h)  # noqa: E731
    lines = [f"# Quality metrics — {target}", "", f"Last {m['runs']} runs. History: ✓ passed, ✗ failed, "
             "~ passed on retry (flaky), - skipped.", "", "## Run trend", "",
             "| Run | Tests | Pass rate | Duration (s) |", "| --- | --- | --- | --- |"]
    rate = lambda r: "-" if r is None else f"{r:.0%}"  # noqa: E731
    lines += [f"| {t['run']} | {t['tests']} | {rate(t['passRate'])} | {t['durationS']} |" for t in m["trend"]]
    for title, key, empty in (("Flaky tests", "flaky", "No flaky tests."),
                              ("Always-failing tests", "alwaysFailing", "No always-failing tests.")):
        lines += ["", f"## {title}", ""]
        lines += [f"- [{r['project']}] {r['test']} — `{history(r['history'])}`" for r in m[key]] or [empty]
    lines += ["", "## Slowest tests", "", "| Test | Project | Avg. duration (ms) |", "| --- | --- | --- |"]
    lines += [f"| {r['test']} | {r['project']} | {r['avgMs']} |" for r in m["slowest"]]
    lines += ["", "## Most frequent findings (non-failing)", ""]
    lines += [f"- {f['count']}× {f['finding']}" for f in m["topFindings"]] or ["No findings."]
    return "\n".join(lines) + "\n"


def main() -> int:
    settings = Settings.load()
    ap = argparse.ArgumentParser(prog="python -m qa_agents.cli.metrics")
    ap.add_argument("--target", choices=list(settings.targets), default=settings.default_target)
    ap.add_argument("--window", type=int, default=settings.artifacts.metrics_window)
    ap.add_argument("--include-pipeline", action="store_true", help="Also include agent pipeline rounds")
    args = ap.parse_args()

    runs = load_runs(settings.paths.run_archive / args.target, args.window, args.include_pipeline)
    if not runs:
        print(f"No runs in the archive: {settings.paths.run_archive / args.target}")
        return 0
    metrics = compute(runs)
    out = settings.paths.reports
    out.mkdir(parents=True, exist_ok=True)
    (out / f"metrics_{args.target}.md").write_text(to_markdown(args.target, metrics), encoding="utf-8")
    (out / f"metrics_{args.target}.json").write_text(
        json.dumps(stamp({"target": args.target, **metrics}, kind="metrics", producer="qa_agents.cli.metrics"),
                   indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(runs)} runs | flaky: {len(metrics['flaky'])} | always failing: {len(metrics['alwaysFailing'])}"
          f"\nReport: {out / f'metrics_{args.target}.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
