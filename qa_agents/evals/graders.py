"""Eval graders: the pipeline's quality gates plus a comparison with the golden set's expected result."""
from __future__ import annotations

from typing import Callable

from qa_agents.core.quality_gates import Check, check_generated_tests, check_heal_proposal, check_report_summary
from qa_agents.core.settings import Settings

Grader = Callable[[dict, dict, Settings], list[Check]]


def _target(case: dict, settings: Settings) -> str:
    return case.get("target", settings.eval.target)


def grade_generator(case: dict, out: dict, settings: Settings) -> list[Check]:
    return check_generated_tests(case["input"]["acceptance_criteria"], out,
                                 settings.allowed_paths("generator", _target(case, settings)))


def grade_triage(case: dict, out: dict, settings: Settings) -> list[Check]:
    expected = case["expected"]["category"]
    confidence = out.get("confidence")
    return [
        Check("correct category", out.get("category") == expected, f"expected={expected}, got={out.get('category')}"),
        Check("evidence written", bool(str(out.get("evidence", "")).strip())),
        Check("confidence between 0 and 1", isinstance(confidence, (int, float)) and 0 <= confidence <= 1,
              str(confidence)),
    ]


def grade_healer(case: dict, out: dict, settings: Settings) -> list[Check]:
    expected = case["expected"]["new_locator"]
    if expected is None:
        return [Check("made no change when unsure", out.get("new_locator") is None,
                      f"got={out.get('new_locator')}")]
    task = case["input"]
    return [Check("picked the right element", out.get("new_locator") == expected,
                  f"expected={expected}, got={out.get('new_locator')}")] + check_heal_proposal(
        task["page_object_source"], out, task["dom_snapshot"], settings.allowed_paths("healer", _target(case, settings)))


def grade_reporter(case: dict, out: dict, settings: Settings) -> list[Check]:
    return check_report_summary(case["input"], out)


def grade_explorer(case: dict, out: dict, settings: Settings) -> list[Check]:
    expected = case["expected"]
    gaps = " | ".join(str(g.get("subject", "")).lower() for g in out.get("coverage_gaps", []))
    suspected = out.get("suspected_bugs", [])
    known = out.get("already_known", [])
    checks = [Check("answer has every section", all(k in out for k in (
        "summary", "coverage_gaps", "suspected_bugs", "already_known", "proposed_scenarios")), str(sorted(out)))]
    checks += [Check(f"gap found: {s}", s.lower() in gaps, gaps) for s in expected.get("gaps_include", [])]
    checks += [Check(f"no gap for a covered element: {s}", s.lower() not in gaps, gaps)
               for s in expected.get("gaps_exclude", [])]
    if "suspected" in expected:
        checks.append(Check("new bugs reported", len(suspected) == expected["suspected"], f"got {len(suspected)}"))
    if "known" in expected:
        checks.append(Check("known bugs not reported as new", len(known) == expected["known"], f"got {len(known)}"))
    checks += [Check("every suspected bug has steps and evidence", all(b.get("steps") and b.get("evidence")
                                                                      for b in suspected))]
    return checks


GRADERS: dict[str, Grader] = {
    "generator": grade_generator,
    "triage": grade_triage,
    "healer": grade_healer,
    "reporter": grade_reporter,
    "explorer": grade_explorer,
}
