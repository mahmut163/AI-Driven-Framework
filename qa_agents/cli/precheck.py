"""Environment precheck: is the target site ready for testing?

    python -m qa_agents.cli.precheck --target toolshop --env with-bugs
    python -m qa_agents.cli.precheck --target shopdemo --url http://127.0.0.1:4173   (when the local app is running)

Read-only: creates no data, does not log in. Checks:
  1. Does the entry page open (HTTP 2xx/3xx, within the time limit)?
  2. Does it return the expected app (is the target's `ready_marker` text in the HTML)? A maintenance or error
     page is caught here even when it returns 200.

Exit code: 0 = tests may run, 1 = do not run (reason on screen and in output/reports/precheck_<target>.json).
In CI this is the stage before the UI tests: while the environment is down it yields one clear
"environment problem" result instead of hundreds of red tests and wrong self-heals/bugs.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_agents.core.contracts import stamp
from qa_agents.core.settings import Settings
from qa_agents.tools.precheck import run_checks, wait_for_data_reset


def main() -> int:
    settings = Settings.load()
    ap = argparse.ArgumentParser(prog="python -m qa_agents.cli.precheck")
    ap.add_argument("--target", choices=list(settings.targets), default=settings.default_target)
    ap.add_argument("--env", help="Target environment (config/settings.json -> environments), e.g. with-bugs")
    ap.add_argument("--url", help="Give the target URL directly (when no environment is defined)")
    args = ap.parse_args()
    target = settings.target(args.target)
    if target.is_local and not args.url:
        print(f"'{target.name}' is a local target: Playwright starts the app itself, precheck skipped.")
        return 0
    base_url = args.url or target.url_for(args.env or os.environ.get("QA_ENV"))

    wait_for_data_reset(target)
    checks = run_checks(target, base_url, settings.precheck.timeout_s)
    ok = all(c.passed for c in checks)
    for c in checks:
        print(f"{'[OK]' if c.passed else '[X] '} {c.name}: {c.detail}")
    print("Environment ready, tests may run." if ok else "Environment not ready: do not run the UI tests.")

    out = settings.paths.reports / f"precheck_{target.name}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(stamp({"target": target.name, "url": base_url, "ready": ok,
                                     "checks": [asdict(c) for c in checks]},
                                    kind="precheck", producer="qa_agents.cli.precheck"), indent=2, ensure_ascii=False),
                   encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
