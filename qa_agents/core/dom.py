"""Simple queries over page HTML (for the static runner and the mock agents).

In a real browser run Playwright owns the DOM; this module only reads HTML.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from html.parser import HTMLParser

from qa_agents.core.locators import CSS, TEST_ID, Locator

_VOID_TAGS = {"input", "img", "br", "hr", "meta", "link"}
_CONTAINER_TAGS = {"form", "div", "section", "main", "header", "table", "tbody"}


@dataclass
class Element:
    tag: str
    attrs: dict[str, str]
    text: str = field(default="")


class _Parser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.elements: list[Element] = []
        self._open: list[Element] = []

    def handle_starttag(self, tag, attrs):
        el = Element(tag, {k: v or "" for k, v in attrs})
        self.elements.append(el)
        if tag not in _VOID_TAGS:
            self._open.append(el)

    def handle_endtag(self, tag):
        if self._open:
            self._open.pop()

    def handle_data(self, data):
        if self._open:
            self._open[-1].text += data.strip()


def parse(html: str) -> list[Element]:
    parser = _Parser()
    parser.feed(html or "")
    return parser.elements


def locator_of(el: Element) -> Locator | None:
    """Preferred locator for an element: data-testid first, then id."""
    if el.attrs.get("data-testid"):
        return Locator(TEST_ID, el.attrs["data-testid"])
    if el.attrs.get("id"):
        return Locator(CSS, f"#{el.attrs['id']}")
    return None


def _attr_and_value(locator: Locator) -> tuple[str, str]:
    if locator.strategy == TEST_ID:
        return "data-testid", locator.value
    if locator.value.startswith("#"):
        return "id", locator.value[1:]
    raise ValueError(f"Unsupported CSS selector: {locator.value}")


def tag_of(html: str, locator: Locator) -> str | None:
    """HTML tag of the first element the locator points to (None when it is not in the DOM)."""
    return next((el.tag for el in parse(html) if locator_of(el) == locator), None)


def exists(html: str, locator: Locator) -> bool:
    attr, value = _attr_and_value(locator)
    if any(el.attrs.get(attr) == value for el in parse(html)):
        return True
    # Elements rendered later by JavaScript sit in the HTML as template text:
    # if it appears inside a tag such as `<tr data-testid="cart-item">`, treat it as present.
    return re.search(rf'<\w+[^<>]*\b{attr}="{re.escape(value)}"', html or "") is not None


def count(html: str, locator: Locator) -> int:
    """Number of elements the locator matches (self-heal accepts exactly one)."""
    attr, value = _attr_and_value(locator)
    parsed = sum(el.attrs.get(attr) == value for el in parse(html))
    if parsed:
        return parsed
    return len(re.findall(rf'<\w+[^<>]*\b{attr}="{re.escape(value)}"', html or ""))


def find_similar(html: str, locator: Locator) -> Locator | None:
    """Returns the interactive element whose name is most similar to the broken locator."""
    best, best_score = None, 0
    for el in parse(html):
        if el.tag in _CONTAINER_TAGS:
            continue
        candidate = locator_of(el)
        if candidate is None or candidate == locator:
            continue
        score = candidate.similarity_to(locator, el.tag)
        if score > best_score:
            best, best_score = candidate, score
    return best
