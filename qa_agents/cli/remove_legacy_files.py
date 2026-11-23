"""Brings an older checkout to the current folder layout (npm run migrate).

    python -m qa_agents.cli.remove_legacy_files            # list only (changes nothing)
    python -m qa_agents.cli.remove_legacy_files --apply    # move and delete what is listed

Run outputs from the old layout are MOVED into output/ (bug records, run history and reports are kept).
Old source folders whose content now lives elsewhere are DELETED, but only when their new home exists.
Touches only the paths in the explicit lists below.
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from qa_agents.core.settings import ROOT

# Old run-output folder -> its place under output/ (config/settings.json -> paths)
MOVED_OUTPUTS = {
    ".auth": "output/auth",
    ".qa": "output/state",
    "test-results": "output/test-results",
    "playwright-report": "output/playwright-report",
    "reports": "output/reports",
    "traces": "output/traces",
    "evals/results": "output/eval-results",
}

# (old path, path that must exist before the old one may go)
LEGACY_PATHS = [
    # The Python side moved into one package, qa_agents/ (old top-level folders -> qa_agents/<name>)
    ("agents", "qa_agents/agents"),
    ("orchestrator", "qa_agents/orchestrator"),
    ("llm", "qa_agents/llm"),
    ("evals", "qa_agents/evals"),
    ("core", "qa_agents/core"),
    ("tools", "qa_agents/tools"),
    ("scripts", "qa_agents/cli"),
    ("framework_tests", "qa_agents/tests"),
    ("tests", "qa_agents/tests"),
    # Sources that moved: stories + scenarios -> test-design/<target>/
    ("stories", "test-design"),
    ("scenarios", "test-design"),
    # The agents' workspace is recreated on every pipeline run (now output/workspace)
    ("workspace", None),
    # Old settings and helpers (replaced by config/ and qa_agents/core/)
    ("config.json", None),
    ("utils", None),
    ("fixtures", None),
    # Old Playwright folder ui/ (also the older ui/pages, ui/saucedemo...): now ui-tests/ (UI tests) and
    # test-support/ (shared data, API client, helpers). Deleted only once ui-tests/ exists.
    ("ui", "ui-tests"),
    # toolshop no longer logs in with a shared demo account before the run (settings: shared_session false)
    ("ui-tests/toolshop/setup", None),
    # Payment request builders moved to test-support (the UI tests place orders with them too)
    ("api-tests/toolshop/payloads.ts", "test-support/toolshop/api/payloads.ts"),
    # The five end-to-end journeys became three distinct ones (E2E-S01 full journey, S02 guest -> customer, S03 rental)
    ("test-design/toolshop/scenarios/E2E-S01-new-customer-card-order.json", "test-design/toolshop/scenarios/E2E-S01-full-customer-journey.json"),
    ("test-design/toolshop/scenarios/E2E-S01-new-customer-card-order.md", "test-design/toolshop/scenarios/E2E-S01-full-customer-journey.json"),
    ("test-design/toolshop/scenarios/E2E-S02-guest-bank-transfer.json", "test-design/toolshop/scenarios/E2E-S01-full-customer-journey.json"),
    ("test-design/toolshop/scenarios/E2E-S02-guest-bank-transfer.md", "test-design/toolshop/scenarios/E2E-S01-full-customer-journey.json"),
    ("test-design/toolshop/scenarios/E2E-S04-sign-in-at-checkout.json", "test-design/toolshop/scenarios/E2E-S01-full-customer-journey.json"),
    ("test-design/toolshop/scenarios/E2E-S04-sign-in-at-checkout.md", "test-design/toolshop/scenarios/E2E-S01-full-customer-journey.json"),
    ("test-design/toolshop/scenarios/E2E-S05-returning-customer.json", "test-design/toolshop/scenarios/E2E-S01-full-customer-journey.json"),
    ("test-design/toolshop/scenarios/E2E-S05-returning-customer.md", "test-design/toolshop/scenarios/E2E-S01-full-customer-journey.json"),
    ("config/pages.json", None),
    # Demo pages no longer used
    ("app/v1/dashboard", None),
    ("app/v2/dashboard", None),
    # Removed saucedemo target (replaced by toolshop)
    ("config/pages/saucedemo.json", None),
]


def _merge_move(source: Path, destination: Path) -> None:
    """Moves source into destination; files already at the destination win (they are newer)."""
    if not destination.exists():
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(source), str(destination))
        return
    for item in source.iterdir():
        target = destination / item.name
        if item.is_dir():
            _merge_move(item, target)
        elif not target.exists():
            shutil.move(str(item), str(target))
    shutil.rmtree(source)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="Really move and delete the listed paths")
    args = ap.parse_args()

    moves = [(ROOT / old, ROOT / new) for old, new in MOVED_OUTPUTS.items() if (ROOT / old).exists()]
    deletions, kept = [], []
    for old, needs in LEGACY_PATHS:
        if (ROOT / old).exists():
            (deletions if needs is None or (ROOT / needs).exists() else kept).append((ROOT / old, needs))
    if not moves and not deletions:
        print("Nothing to do: the layout is current.")
        return 0

    for source, destination in moves:
        print(f"{'moving' if args.apply else 'would move'}: {source.relative_to(ROOT).as_posix()} -> "
              f"{destination.relative_to(ROOT).as_posix()}")
        if args.apply:
            _merge_move(source, destination)
    for path, _ in deletions:
        print(f"{'deleting' if args.apply else 'would delete'}: {path.relative_to(ROOT).as_posix()}")
        if args.apply:
            shutil.rmtree(path) if path.is_dir() else path.unlink()
    for path, needs in kept:
        print(f"keeping {path.relative_to(ROOT).as_posix()}: its new home {needs}/ does not exist yet")
    if not args.apply:
        print("\nTo apply: python -m qa_agents.cli.remove_legacy_files --apply")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
