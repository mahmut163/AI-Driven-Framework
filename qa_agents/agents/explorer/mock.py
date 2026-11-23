"""Mock policy of the explorer's analysis step (no model call).

Compares the observations and the inventory with the coverage map by plain text matching.
Deliberate weakness: it only finds a known bug when the words overlap, and only finds an element in the map when its
id, label or text appears there literally. A real model also matches meaning ("cannot be reached by keyboard" =
"not focusable"); the eval set measures the difference (explorer.jsonl).
"""
from __future__ import annotations

import re

_WORD = re.compile(r"[a-z0-9]{4,}")
# Words every screen has: they say nothing about which behaviour an issue is about.
_COMMON = {"known", "button", "field", "name", "text", "page", "screen", "with", "without", "when", "that", "this",
           "shows", "shown"}


def _words(text: str) -> set[str]:
    return set(_WORD.findall(text.lower())) - _COMMON


def _subject(item: dict) -> str:
    if item.get("unnamed"):
        return f"unnamed button ({item['key'].rsplit('.', 1)[-1]})"
    subject = str(item.get("testId") or item.get("label") or item.get("text") or item["key"]).replace("*", "").strip()
    return subject if len(subject) <= 80 else f"{subject[:77]}..."


def _mentioned(item: dict, coverage_map: str) -> bool:
    text = coverage_map.lower()
    return any(str(value).replace("*", "").strip().lower() in text
               for value in (item.get("testId"), item.get("label"), item.get("text")) if value)


def respond(task: dict) -> dict:
    coverage_map: str = task.get("coverage_map") or ""
    known: list[str] = task.get("known_bugs") or []
    inventory: list[dict] = task.get("inventory") or []
    issues: list[dict] = (task.get("observations") or {}).get("issues") or []

    # Containers ("element" kind without text) are structure, not something a customer checks.
    gaps = [item for item in inventory if item["kind"] != "element" and not _mentioned(item, coverage_map)]
    suspected, already = [], []
    for issue in issues:
        title = issue.get("title", "")
        match = next((bug for bug in known if len(_words(title) & _words(bug)) >= 3), None)
        if match:
            already.append({"title": title, "known_bug": match})
        elif issue.get("steps") and issue.get("evidence"):
            suspected.append({**{k: issue.get(k) for k in ("title", "kind", "steps", "expected", "actual", "evidence")},
                              "confidence": 0.5})
    return {
        "screen": task.get("screen"),
        "summary": (f"{len(inventory)} elements compared with the coverage map: {len(gaps)} not mentioned. "
                    f"{len(issues)} issues observed: {len(suspected)} new, {len(already)} already known."),
        "coverage_gaps": [{"subject": _subject(g), "why": f"{g['kind']} on the screen, not in the coverage map",
                           "proposed_test": f"the {_subject(g)} {g['kind']} is shown as expected"} for g in gaps],
        "suspected_bugs": suspected,
        "already_known": already,
        "proposed_scenarios": [{"title": s["title"], "type": "negative", "priority": "P2", "steps": s["steps"]}
                               for s in suspected],
    }
