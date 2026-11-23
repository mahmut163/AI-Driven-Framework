"""Builds Playwright spec files from templates (used by the test generator in mock mode).

Rules for the generated file (same as CONTRIBUTING.md):
  - Each file is a single test.describe block tagged @regression; critical-path tests also get @smoke.
  - Tests that need a session start from the one saved by auth.setup.ts; login tests run anonymously.
  - Only symbols that are used get imported.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

INDENT = "  "
REGRESSION_TAG = "@regression"
SMOKE_TAG = "@smoke"


@dataclass(frozen=True)
class Template:
    keywords: tuple[str, ...]
    title: str
    body: str
    needs_session: bool = False   # must start with a session (auth.setup.ts)
    smoke: bool = False           # critical-path test?
    story: str | None = None      # only for this story (keywords stay short and unambiguous per story)


@dataclass(frozen=True)
class TargetTemplates:
    """A target's test templates and spec file rules."""
    templates: tuple[Template, ...]       # order matters: the first match wins
    fixtures: tuple[str, ...]             # fixtures tests may take
    imports: dict[str, str]               # symbol -> module
    session_start_steps: str              # common first step of session tests (e.g. open the product list)
    login_steps: str                      # when an anonymous test needs a session
    login_suite: str
    flow_suite: str


def _indent(code: str, level: int) -> str:
    return "\n".join(INDENT * level + line if line else line for line in code.splitlines())


def _uses(code: str, symbol: str) -> bool:
    # Matches preceded by '/' are text inside a regex (e.g. /\/products\//), not symbol usage; words in whole-line
    # comments are not usage either (a comment saying "page" must not pull in the page fixture).
    code = re.sub(r"(?m)^\s*//.*$", "", code)
    return re.search(rf"(?<![/\w.]){re.escape(symbol)}\b", code) is not None


def _test_block(t: "Template", body: str, fixtures: tuple[str, ...]) -> str:
    used = ", ".join(f for f in fixtures if _uses(body, f))
    options = f" {{ tag: '{SMOKE_TAG}' }}," if t.smoke else ""
    return f"  test('{t.title}',{options} async ({{ {used} }}) => {{\n{_indent(body, 2)}\n  }});"


def _imports(code: str, imports: dict[str, str]) -> str:
    by_module: dict[str, list[str]] = {}
    for symbol, module in imports.items():
        if _uses(code, symbol):
            by_module.setdefault(module, []).append(symbol)
    return "\n".join(f"import {{ {', '.join(symbols)} }} from '{module}';" for module, symbols in by_module.items())


def match(criterion: str, templates: tuple[Template, ...], story: str | None = None) -> Template:
    low = criterion.lower()
    # Templates of this story first, then the shared ones (story=None); other stories' templates never match.
    candidates = [t for t in templates if t.story == story] + [t for t in templates if t.story is None]
    for template in candidates:
        if any(k in low for k in template.keywords):
            return template
    # Deliberate weakness: a test without assertions for an unknown criterion (eval: gen-003)
    return Template((), re.sub(r"['\n]", "", criterion)[:60], "// TODO: write the steps for this criterion")


def build(task: dict, rules: TargetTemplates) -> dict:
    criteria = task["acceptance_criteria"]
    chosen = [match(c, rules.templates, task.get("story_id")) for c in criteria]
    session_suite = bool(chosen) and all(t.needs_session for t in chosen)

    blocks = []
    if session_suite:
        blocks.append(f"  test.beforeEach(async ({{ {_first_fixture(rules.session_start_steps, rules.fixtures)} }}) => {{\n"
                      f"{_indent(rules.session_start_steps, 2)}\n  }});")
    else:
        blocks.append("  // These tests start in a clean browser, without the saved session.\n  test.use(anonymous);")
    for t in chosen:
        body = f"{rules.login_steps}\n{t.body}" if t.needs_session and not session_suite else t.body
        blocks.append(_test_block(t, body, rules.fixtures))

    suite = task.get("suite") or (rules.flow_suite if session_suite else rules.login_suite)
    suite_code = (f"test.describe('{suite}', {{ tag: '{REGRESSION_TAG}' }}, () => {{\n"
                  + "\n\n".join(blocks) + "\n});\n")
    return {
        "files": [{"path": task["target_file"], "content": f"{_imports(suite_code, rules.imports)}\n\n{suite_code}"}],
        "coverage": [{"criterion": c, "test": t.title} for c, t in zip(criteria, chosen)],
        "assumptions": [],
    }


def _first_fixture(code: str, fixtures: tuple[str, ...]) -> str:
    return ", ".join(f for f in fixtures if _uses(code, f))
