"""Deterministic quality checks.

The same checks are used in two places:
  - the pipeline's quality gate: before agent output is written to the repo
  - the eval graders: when agents are measured against the golden sets
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from qa_agents.core import dom
from qa_agents.core.locators import Locator

_TEST_BLOCK_SPLIT = re.compile(r"\n\s*test\(")   # excludes test.beforeEach / test.describe
_FORBIDDEN_PATTERNS = re.compile(r"test\.only|waitForTimeout|page\.pause\(")
# Playwright assertions: expect(...), expect.soft(...) and the retrying expect.poll(...).
_ASSERTION = re.compile(r"\bexpect(?:\.(?:soft|poll))?\(")
# Patterns that prove nothing or leave a security hole.
_WEAK_PATTERNS = {
    "placeholder (TODO/FIXME/placeholder)": re.compile(r"\b(?:TODO|FIXME)\b|placeholder assertion|replace with actual", re.I),
    "body-visibility-only check": re.compile(r"expect\(\s*page\.locator\(\s*['\"]body['\"]\s*\)\s*\)\.toBeVisible"),
    "logging secrets": re.compile(r"console\.\w+\([^)]*(?:password|token|cookie|authorization|secret)", re.I),
    "'as any' that blinds type checking": re.compile(r"\bas\s+any\b"),
    "XPath locator": re.compile(r"(?:locator|\$)\(\s*['\"`](?:xpath=|//)"),
}


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    detail: str = ""


def _within(path: str | None, allowed_prefixes: list[str]) -> bool:
    return bool(path) and any(path.startswith(p) for p in allowed_prefixes)


def check_generated_tests(criteria: list[str], output: dict, allowed_prefixes: list[str]) -> list[Check]:
    files = output.get("files") or []
    content = "\n".join(f.get("content", "") for f in files)
    test_blocks = _TEST_BLOCK_SPLIT.split(content)[1:]
    with_assertion = sum(bool(_ASSERTION.search(block)) for block in test_blocks)
    covered = {c.get("criterion") for c in output.get("coverage", [])}
    missing = [c for c in criteria if c not in covered]
    return [
        Check("output format is valid", bool(files) and "coverage" in output, ", ".join(output)),
        Check("writes only to allowed folders", bool(files) and all(_within(f.get("path"), allowed_prefixes) for f in files),
              ", ".join(str(f.get("path")) for f in files)),
        Check("every test has an assertion", bool(test_blocks) and with_assertion == len(test_blocks),
              f"{with_assertion}/{len(test_blocks)} tests contain an assertion"),
        Check("every acceptance criterion is covered", not missing, f"missing: {missing}" if missing else ""),
        Check("no forbidden patterns (test.only, waitForTimeout, page.pause)", not _FORBIDDEN_PATTERNS.search(content)),
        Check("no weak/unsafe patterns", not (weak := [n for n, rx in _WEAK_PATTERNS.items() if rx.search(content)]),
              ", ".join(weak)),
        Check("brackets are balanced (pre-compile check)",
              content.count("{") == content.count("}") and content.count("(") == content.count(")")),
    ]


def changed_line_count(before: str, after: str) -> int:
    a, b = before.splitlines(), after.splitlines()
    return sum(1 for x, y in zip(a, b) if x != y) + abs(len(a) - len(b))


def check_heal_proposal(original_source: str, output: dict, dom_html: str, allowed_prefixes: list[str],
                        visible: frozenset[Locator] | None = None) -> list[Check]:
    """`visible`: elements visible at the moment of failure. When known, the new locator must be one of them:
    the HTML also holds hidden elements (e.g. a previous wizard step) and name similarity can mislead."""
    new_css = output.get("new_locator")
    new_source = output.get("new_source") or ""
    changed = changed_line_count(original_source, new_source)
    visibility = []
    if visible is not None:
        target = Locator.from_css(new_css) if new_css else None
        visibility = [Check("new locator points to a visible element", target in visible,
                            f"{new_css} {'visible' if target in visible else 'in the DOM but hidden'}")]
    old_css = output.get("old_locator")
    new_tag = dom.tag_of(dom_html, Locator.from_css(new_css)) if new_css else None
    keeps_role = bool(new_css and old_css) and Locator.from_css(new_css).keeps_role_of(Locator.from_css(old_css),
                                                                                      new_tag)
    return visibility + [
        Check("new locator is the same kind of element", keeps_role,
              f"{old_css} {sorted(Locator.from_css(old_css).role_tokens) if old_css else ''} -> "
              f"{new_css} <{new_tag}>"),
        Check("new locator matches exactly one element",
              bool(new_css) and (hits := dom.count(dom_html, Locator.from_css(new_css))) == 1,
              f"{new_css} -> {hits if new_css else 0} element(s)"),
        Check("only an allowed file changed", _within(output.get("changed_file"), allowed_prefixes),
              str(output.get("changed_file"))),
        Check("exactly one line changed", changed == 1, f"{changed} line(s) changed"),
    ]


def report_truth(task: dict) -> dict:
    """The real counts of a run, computed from the reporter agent's own input (never from its output)."""
    results = task["results"]
    return {
        "total": len(results),
        "passed": sum(r["status"] == "passed" for r in results),
        "failed": sum(r["status"] == "failed" for r in results),
        "skipped": sum(r["status"] == "skipped" for r in results),
        "self_healed": sum(bool(r.get("healed")) and r["status"] == "passed" for r in results),
        "bug_count": len(task.get("bugs", [])),
    }


def check_report_summary(task: dict, output: dict) -> list[Check]:
    """Every number in the reporter's output must match the real results; the summary must not be empty."""
    checks = [Check(f"'{field}' matches the real result", output.get(field) == value,
                    f"real={value}, in report={output.get(field)}")
              for field, value in report_truth(task).items()]
    checks.append(Check("summary written", bool(str(output.get("summary", "")).strip())))
    return checks


def factual_summary(truth: dict) -> str:
    """A plain summary built only from the real counts (used when the agent's numbers cannot be trusted)."""
    parts = [f"{truth['passed']} of {truth['total']} tests passed"]
    parts += [f"{truth[k]} {label}" for k, label in (("failed", "failed"), ("skipped", "skipped")) if truth[k]]
    text = ", ".join(parts) + "."
    if truth["self_healed"]:
        text += f" {truth['self_healed']} passed after a self-heal (human-approved)."
    if truth["bug_count"]:
        text += f" {truth['bug_count']} bug record(s)."
    return text
