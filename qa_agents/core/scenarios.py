"""Test scenarios: the manual test case behind every automated test.

Each scenario lives in test-design/<target>/scenarios/<ID>.json (the source of truth, `aqd-scenario/v1`) with a Markdown
twin <ID>.md generated from it, plus an INDEX.md per target. A scenario is what a tester would follow by hand:
preconditions, test data, numbered steps with the expected result of each step, and cleanup.

Traceability: story -> acceptance criterion -> scenario -> automated test. The scenario's `title` is exactly
the automated test's title, so a failing test (and its bug record) points straight to its manual steps.

Never edit the .md by hand: change the .json and run `npm run scenarios`.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

SCHEMA = "aqd-scenario/v1"
TYPES = ("positive", "negative")
PRIORITIES = ("P1", "P2", "P3")


@dataclass(frozen=True)
class Step:
    id: int
    intent: str      # what the tester does, in business language
    via: str         # how automation does it: page object member / method (no raw locators)
    expected: str    # what must be true after this step


@dataclass(frozen=True)
class Scenario:
    id: str
    title: str
    story: str
    criterion: str
    type: str
    priority: str
    tags: tuple[str, ...]
    preconditions: tuple[str, ...]
    test_data: dict
    steps: tuple[Step, ...]
    expected: tuple[str, ...]
    cleanup: str | None
    open_questions: tuple[str, ...] = field(default_factory=tuple)
    path: Path | None = None

    @classmethod
    def from_file(cls, path: Path) -> "Scenario":
        doc = json.loads(path.read_text(encoding="utf-8"))
        problems = validate(doc, path.stem)
        if problems:
            raise ValueError(f"{path}: " + "; ".join(problems))
        s = doc["scenario"]
        return cls(
            id=s["id"], title=s["title"], story=s["story"], criterion=s["criterion"], type=s["type"],
            priority=s["priority"], tags=tuple(s["tags"]), preconditions=tuple(s["preconditions"]),
            test_data=s.get("testData", {}),
            steps=tuple(Step(st["id"], st["intent"], st["via"], st["expected"]) for st in s["steps"]),
            expected=tuple(s["expected"]), cleanup=s.get("cleanup"),
            open_questions=tuple(s.get("openQuestions", [])), path=path,
        )


def validate(doc: dict, file_stem: str | None = None) -> list[str]:
    """Contract check of one scenario file. Returns the problems found (empty = valid)."""
    problems = []
    if doc.get("schemaVersion") != SCHEMA:
        problems.append(f"schemaVersion must be {SCHEMA}")
    for key in ("producer", "generatedAt", "target", "scenario"):
        if key not in doc:
            problems.append(f"missing '{key}'")
    s = doc.get("scenario") or {}
    for key in ("id", "title", "story", "criterion", "type", "priority", "tags", "preconditions", "steps",
                "expected"):
        if not s.get(key):
            problems.append(f"scenario.{key} is empty")
    if file_stem and s.get("id") != file_stem:
        problems.append(f"id '{s.get('id')}' must match the file name '{file_stem}'")
    if s.get("type") not in TYPES:
        problems.append(f"type must be one of {TYPES}")
    if s.get("priority") not in PRIORITIES:
        problems.append(f"priority must be one of {PRIORITIES}")
    if "cleanup" not in s:
        problems.append("cleanup is required (null for read-only scenarios)")
    for i, step in enumerate(s.get("steps") or [], start=1):
        if step.get("id") != i:
            problems.append(f"step ids must be 1..n in order (step {i} has id {step.get('id')})")
        for key in ("intent", "via", "expected"):
            if not str(step.get(key, "")).strip():
                problems.append(f"step {i}: '{key}' is empty")
    return problems


def load_all(folder: Path) -> list[Scenario]:
    """Every scenario in a target's scenario folder (settings.paths.scenarios(target))."""
    return sorted((Scenario.from_file(p) for p in folder.glob("*.json")), key=lambda s: s.id) \
        if folder.is_dir() else []


def find_by_title(folder: Path, title: str) -> Scenario | None:
    return next((s for s in load_all(folder) if s.title == title), None)


# ---- Markdown twin ---------------------------------------------------------------------------------------------
def to_markdown(s: Scenario) -> str:
    data = " ".join(f"`{k}: {v}`" for k, v in s.test_data.items()) or "—"
    lines = [
        f"# {s.id}",
        "",
        f"**{s.title}**",
        "",
        f"- **Type:** {s.type} · **Priority:** {s.priority} · **Tags:** " + " ".join(f"`{t}`" for t in s.tags),
        f"- **Story:** {s.story}",
        f"- **Acceptance criterion:** {s.criterion}",
        f"- **Test data:** {data}",
        "",
        "## Preconditions",
        "",
        *[f"- {p}" for p in s.preconditions],
        "",
        "## Steps",
        "",
        "| # | Action | Automation | Expected result |",
        "| --- | --- | --- | --- |",
        *[f"| {st.id} | {_cell(st.intent)} | `{_cell(st.via)}` | {_cell(st.expected)} |" for st in s.steps],
        "",
        "## Expected outcome",
        "",
        *[f"- {e}" for e in s.expected],
        "",
        "## Cleanup",
        "",
        f"- {s.cleanup}" if s.cleanup else "- None (read-only scenario).",
    ]
    if s.open_questions:
        lines += ["", "## Open questions", "", *[f"- {q}" for q in s.open_questions]]
    return "\n".join(lines) + "\n"


def index_markdown(target: str, scenarios: list[Scenario]) -> str:
    positive = sum(s.type == "positive" for s in scenarios)
    lines = [
        f"# {target} — test scenarios",
        "",
        f"**{len(scenarios)} scenarios** (`{SCHEMA}`): {positive} positive, {len(scenarios) - positive} negative. "
        "One scenario = one automated test with the same title. The `.json` files are the source of truth; "
        "the `.md` files are generated (`npm run scenarios`).",
        "",
        "| ID | Story | Type | Priority | Tags | What it proves |",
        "| --- | --- | --- | --- | --- | --- |",
        *[f"| [{s.id}]({s.id}.md) | {s.story} | {s.type} | {s.priority} | {' '.join(s.tags)} | {s.title} |"
          for s in scenarios],
    ]
    return "\n".join(lines) + "\n"


def rendered_files(folder: Path, target: str) -> dict[Path, str]:
    """Every Markdown file that must exist in a target's scenario folder, with its expected content."""
    scenarios = load_all(folder)
    files = {s.path.with_suffix(".md"): to_markdown(s) for s in scenarios}
    if scenarios:
        files[folder / "INDEX.md"] = index_markdown(target, scenarios)
    return files


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")
