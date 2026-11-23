"""Screen inventory: compare the last capture with the reviewed baseline, or accept it as the new baseline.

    python -m qa_agents.cli.inventory diff toolshop      # report: output/inventory/<target>/report.md
    python -m qa_agents.cli.inventory diff toolshop --strict   # exit 1 on any difference (CI gate)
    python -m qa_agents.cli.inventory accept toolshop    # capture -> test-design/<target>/inventory (git review)

The capture itself runs in the browser: npm run inventory:<target> (it calls `diff` afterwards).
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_agents.core.inventory import TestIdIndex, compare, load_screens, report
from qa_agents.core.settings import Settings


def _test_code(settings: Settings, target: str) -> list[Path]:
    """Everything that can locate an element: page objects, components, specs, support code of the target."""
    roots = [settings.paths.ui_tests / target, settings.paths.ui_tests / "shared", settings.paths.test_support / target]
    files = [p for root in roots if root.exists() for p in root.rglob("*.ts")]
    # The inventory recipes open screens; they do not check them, so they do not count as test code.
    return [p for p in files if not p.name.endswith(".inventory.ts") and p.name != "inventory.ts"]


def diff(settings: Settings, target: str, strict: bool) -> int:
    captured = settings.paths.inventory / target
    current = load_screens(captured)
    if not current:
        print(f"No capture in {captured}: run `npm run inventory:{target}` first.")
        return 1
    baseline = load_screens(settings.paths.inventory_baselines(target))
    index = TestIdIndex(_test_code(settings, target))
    diffs = [compare(baseline.get(s), current.get(s), s, index) for s in sorted(set(baseline) | set(current))]
    text = report(target, diffs)
    (captured / "report.md").write_text(text, encoding="utf-8")
    new = [d.screen for d in diffs if d.no_baseline]
    changed = [d.screen for d in diffs if d.has_changes and not d.no_baseline]
    untested = sum(len(d.untested) for d in diffs)
    unnamed = sum(len(d.unnamed) for d in diffs)
    print(f"Inventory {target}: {len(diffs)} screens; {len(changed)} differ from the baseline"
          f"{': ' + ', '.join(changed) if changed else ''}; {len(new)} without a baseline yet; "
          f"{untested} test ids no test refers to; {unnamed} buttons without a name.")
    print(f"Report: {captured / 'report.md'}")
    return 1 if strict and (changed or new) else 0


def accept(settings: Settings, target: str) -> int:
    captured = settings.paths.inventory / target
    current = load_screens(captured)
    if not current:
        print(f"No capture in {captured}: run `npm run inventory:{target}` first.")
        return 1
    destination = settings.paths.inventory_baselines(target)
    destination.mkdir(parents=True, exist_ok=True)
    for screen in current:
        shutil.copyfile(captured / f"{screen}.json", destination / f"{screen}.json")
    print(f"{len(current)} screens accepted as the baseline in {destination}. Review the change in git before committing.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["diff", "accept"])
    parser.add_argument("target")
    parser.add_argument("--strict", action="store_true", help="exit 1 when a screen differs from its baseline")
    args = parser.parse_args(argv)
    settings = Settings.load()
    if args.target not in settings.targets:
        parser.error(f"unknown target '{args.target}'")
    if args.command == "diff":
        return diff(settings, args.target, args.strict)
    return accept(settings, args.target)


if __name__ == "__main__":
    raise SystemExit(main())
