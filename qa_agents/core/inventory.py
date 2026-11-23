"""Screen inventory comparison: what changed on a screen since its reviewed baseline, and what no test touches.

The capture (ui-tests/shared/inventory.ts) writes one JSON per screen to output/inventory/<target>/. The reviewed
baseline lives in test-design/<target>/inventory/ (committed). This module compares the two without a browser:

  - added    an element the screen offers now that the baseline does not know (a new field, option, button, text)
  - removed  an element of the baseline the screen no longer offers
  - changed  the same element with other properties (label, options, required, text, ...)
  - untested a test id on the screen that no page object, component or test refers to
  - unnamed  a button without text or accessible name (a screen reader announces just "button")

"untested" is the bridge to the coverage maps (test-design/<target>/coverage/*.md): an element nobody locates is
an element no test checks. It is a hint for review, not proof: a test can reach an element by role or text.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

SCHEMA = "aqd-inventory/v1"
# Properties that are bookkeeping, not what the screen offers.
_META_KEYS = {"key"}


@dataclass
class ScreenDiff:
    screen: str
    added: list[dict] = field(default_factory=list)
    removed: list[dict] = field(default_factory=list)
    changed: list[tuple[dict, dict]] = field(default_factory=list)
    untested: list[str] = field(default_factory=list)
    unnamed: list[str] = field(default_factory=list)
    no_baseline: bool = False
    not_captured: bool = False

    @property
    def has_changes(self) -> bool:
        return bool(self.added or self.removed or self.changed or self.no_baseline or self.not_captured)


def load_screens(folder: Path) -> dict[str, dict]:
    """Screen name -> inventory document, for every *.json in the folder (missing folder: none)."""
    if not folder.exists():
        return {}
    screens = {}
    for path in sorted(folder.glob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        if doc.get("schemaVersion") != SCHEMA:
            raise ValueError(f"{path}: not an inventory file ({SCHEMA})")
        screens[doc["screen"]] = doc
    return screens


def _comparable(item: dict) -> dict:
    return {k: v for k, v in item.items() if k not in _META_KEYS}


def compare(baseline: dict | None, current: dict | None, screen: str, referenced: "TestIdIndex | None" = None) -> ScreenDiff:
    diff = ScreenDiff(screen)
    if current is None:
        diff.not_captured = True
        return diff
    now = {item["key"]: item for item in current["items"]}
    diff.unnamed = [key for key, item in now.items() if item.get("unnamed")]
    if baseline is None:
        diff.no_baseline = True
    else:
        before = {item["key"]: item for item in baseline["items"]}
        diff.added = [now[k] for k in now if k not in before]
        diff.removed = [before[k] for k in before if k not in now]
        diff.changed = [(before[k], now[k]) for k in now if k in before and _comparable(before[k]) != _comparable(now[k])]
    if referenced is not None:
        diff.untested = sorted({item["testId"] for item in now.values() if item.get("testId")
                                and not referenced.covers(item["testId"])})
    return diff


class TestIdIndex:
    """Test ids the test code refers to: quoted strings, and prefixes of patterns like [data-test^="product-"]."""

    _STRING = re.compile(r"""'([^'\n]+)'|"([^"\n]+)"|`([^`$\n]+)(?:\$\{|`)""")
    _PREFIX = re.compile(r"""\^=\s*["']([^"']+)["']""")

    def __init__(self, files: list[Path]):
        self.names: set[str] = set()
        self.prefixes: set[str] = set()
        for path in files:
            text = path.read_text(encoding="utf-8")
            for match in self._STRING.finditer(text):
                value = next(group for group in match.groups() if group is not None)
                self.names.add(value)
                if match.group(3) is not None and match.group(0).endswith("${"):
                    self.prefixes.add(value)
            self.prefixes.update(self._PREFIX.findall(text))

    def covers(self, test_id: str) -> bool:
        return test_id in self.names or any(test_id.startswith(prefix) for prefix in self.prefixes if prefix)


def describe(item: dict) -> str:
    """One line for a report: kind, id/label/text, and the telling properties."""
    name = item.get("testId") or item.get("label") or item.get("text") or item["key"]
    parts = [f"{item['kind']} `{name}`"]
    if item.get("type"):
        parts.append(f"type {item['type']}")
    if item.get("options"):
        parts.append(f"options: {', '.join(item['options'])}")
    if item.get("optionCount"):
        parts.append(f"{item['optionCount']} options")
    if item.get("required"):
        parts.append("required")
    if item["kind"] in ("text", "heading") and item.get("text") and item.get("text") != name:
        parts.append(f'"{item["text"]}"')
    return ", ".join(parts)


def changes_of(before: dict, after: dict) -> str:
    keys = sorted((set(before) | set(after)) - _META_KEYS)
    return "; ".join(f"{k}: {before.get(k)!r} -> {after.get(k)!r}" for k in keys if before.get(k) != after.get(k))


def report(target: str, diffs: list[ScreenDiff]) -> str:
    """Markdown report of a comparison, for review (and as the coverage maps' to-do list)."""
    changed = [d for d in diffs if d.has_changes]
    lines = [f"# Screen inventory: {target}", "",
             f"{len(diffs)} screens compared with the reviewed baseline; {len(changed)} with differences.", "",
             "If a difference is intended: update the screen's coverage map (test-design/<target>/coverage/) and the "
             "tests, then take the capture as the new baseline (`npm run inventory:<target>:accept`).", ""]
    for d in diffs:
        lines.append(f"## {d.screen}")
        if d.not_captured:
            lines += ["", "- **not captured** in this run (the inventory recipe failed or was removed)", ""]
            continue
        if d.no_baseline:
            lines += ["", "- **no baseline yet**: review the capture, then accept it", ""]
        for item in d.added:
            lines.append(f"- **added**: {describe(item)}")
        for item in d.removed:
            lines.append(f"- **removed**: {describe(item)}")
        for before, after in d.changed:
            lines.append(f"- **changed**: {describe(after)} ({changes_of(before, after)})")
        if d.untested:
            lines.append(f"- not referenced by any test or page object: {', '.join(f'`{t}`' for t in d.untested)}")
        if d.unnamed:
            lines.append(f"- accessibility: buttons without text or name: {', '.join(f'`{k}`' for k in d.unnamed)}")
        if not (d.has_changes or d.untested or d.unnamed):
            lines.append("- no differences")
        lines.append("")
    return "\n".join(lines)
