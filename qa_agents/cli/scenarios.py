"""Scenario files: generate the Markdown twins and check that everything is in sync.

    python -m qa_agents.cli.scenarios render     # test-design/<target>/scenarios/*.json -> <ID>.md + INDEX.md (all targets)
    python -m qa_agents.cli.scenarios check      # CI gate: valid JSON, .md up to date, 1:1 with the automated tests

`check` fails (exit 1) when:
  - a scenario file breaks the `aqd-scenario/v1` contract,
  - a .md twin or INDEX.md was edited by hand or not regenerated,
  - an automated test has no scenario, or a scenario has no automated test (titles must match exactly),
  - a scenario's @smoke tag disagrees with the test (critical-path tests and scenarios are tagged together).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_agents.core.models import Story
from qa_agents.core.scenarios import load_all, rendered_files
from qa_agents.core.settings import ROOT, Settings
from qa_agents.tools.runners.ts_parser import parse_spec


def automated_tests(settings: Settings, target: str) -> dict[str, bool]:
    """Title -> is-smoke of the target's automated tests.

    The committed UI specs (ui-tests/<target>/specs/*.spec.ts) are the truth once tests have been promoted. Before that
    (fresh clone, specs not promoted yet) the tests the generator writes for the stories are the reference.
    The hand-written API tests (api-tests/<target>/specs) always count: every one needs its scenario too.
    """
    api = _titles(sorted((settings.paths.api_tests(target) / "specs").glob("*.spec.ts")))
    specs = sorted((settings.paths.ui_tests / target / "specs").glob("*.spec.ts"))
    if specs:
        return {**_titles(specs), **api}
    from qa_agents.agents.generator import mock

    smoke = {t.title: t.smoke for t in mock.TEMPLATE_SETS[target].templates} if target in mock.TEMPLATE_SETS else {}
    generated = {c["test"]: smoke.get(c["test"], False)
                 for story in Story.load_all(settings.paths.stories(target), target).values()
                 for c in mock.respond(story.to_task())["coverage"]}
    return {**generated, **api}


def _titles(specs: list[Path]) -> dict[str, bool]:
    """Title -> is-smoke of every test in these spec files."""
    return {t.title: "@smoke" in t.tags for spec in specs for t in parse_spec(spec.read_text(encoding="utf-8"))}


def problems_for(settings: Settings, target: str) -> list[str]:
    folder = settings.paths.scenarios(target)
    try:
        scenarios = load_all(folder)
    except ValueError as e:
        return [str(e)]
    found = []
    for path, content in rendered_files(folder, target).items():
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            found.append(f"{path.relative_to(ROOT).as_posix()} is out of date (run: npm run scenarios)")
    titles = {s.title for s in scenarios}
    tests = automated_tests(settings, target)
    found += [f"{target}: test '{t}' has no scenario" for t in sorted(tests.keys() - titles)]
    found += [f"{target}: scenario '{t}' has no automated test" for t in sorted(titles - tests.keys())]
    found += [f"{s.id}: @smoke tag must be {'present' if tests[s.title] else 'absent'} (as on the test)"
              for s in scenarios if s.title in tests and ("@smoke" in s.tags) != tests[s.title]]
    return found


def main() -> int:
    settings = Settings.load()
    ap = argparse.ArgumentParser(prog="python -m qa_agents.cli.scenarios")
    ap.add_argument("command", choices=["render", "check"])
    ap.add_argument("--target", choices=list(settings.targets))
    args = ap.parse_args()
    targets = [args.target] if args.target else list(settings.targets)

    if args.command == "render":
        for target in targets:
            files = rendered_files(settings.paths.scenarios(target), target)
            for path, content in files.items():
                path.write_text(content, encoding="utf-8")
            print(f"{target}: {len(files)} file(s) written")
        return 0

    found = [p for target in targets for p in problems_for(settings, target)]
    for p in found:
        print(f"[X] {p}")
    print("Scenarios OK." if not found else f"{len(found)} problem(s).")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
