"""Common Python representation of Playwright locators.

The same locator shows up in three places in three forms:
  - in page object source      : this.page.getByTestId('discount')
  - in Playwright error messages: getByTestId('discount')
  - in DOM lookups / eval data  : [data-testid="discount"]
This module turns all of them into a single `Locator`.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

CSS = "css"
TEST_ID = "testid"

# Words in a locator name that say WHAT KIND of element it is. A self-heal may change the name, never the kind:
# 'email-error' (a validation message) must not become '#email' (the input) just because both say "email".
ROLE_WORDS = frozenset({"error", "message", "toast", "alert", "warning", "button", "link", "input", "field", "menu",
                        "title", "label", "count", "quantity", "total", "subtotal", "discount", "price", "icon",
                        "tab", "checkbox", "dropdown", "dialog", "modal"})
_ROLE_SYNONYMS = {"btn": "button", "submit": "button", "msg": "message", "err": "error", "qty": "quantity"}
# Controls are identified by what they DO, so a renamed button may match another button by kind alone
# ('#login-btn' -> '#signin-btn'). Text elements (messages, totals, ...) are identified by what they are ABOUT and
# need a shared subject word: 'email-error' must never match 'login-error' just because both are errors.
CONTROL_ROLES = frozenset({"button", "link", "input", "dropdown", "checkbox", "tab", "menu"})
# What an element's tag says about its kind (used when the new element's tag is known from the DOM).
TAG_ROLES = {"button": "button", "a": "link", "input": "input", "textarea": "input", "select": "dropdown"}

_EXPRESSION_RE = re.compile(r"(locator|getByTestId)\('([^']+)'\)")
_TEST_ID_CSS_RE = re.compile(r'\[data-testid="([^"]+)"\]')


@dataclass(frozen=True)
class Locator:
    strategy: str
    value: str

    @classmethod
    def from_css(cls, selector: str) -> "Locator":
        m = _TEST_ID_CSS_RE.fullmatch(selector)
        return cls(TEST_ID, m.group(1)) if m else cls(CSS, selector)

    @property
    def css(self) -> str:
        return f'[data-testid="{self.value}"]' if self.strategy == TEST_ID else self.value

    @property
    def source(self) -> str:
        """The expression as it appears in page objects and error messages."""
        return f"getByTestId('{self.value}')" if self.strategy == TEST_ID else f"locator('{self.value}')"

    @property
    def name_tokens(self) -> set[str]:
        """'#add-to-cart' -> {'add', 'to', 'cart'}; used to look for name similarity."""
        return {t for t in re.split(r"[^a-z0-9\u00e7\u011f\u0131\u00f6\u015f\u00fc]+", self.value.lower()) if len(t) > 1}

    @property
    def subject_tokens(self) -> set[str]:
        """The name minus its element-kind words: 'email-error' -> {'email'}. Similarity is judged on these;
        sharing only a kind word ('login-error' vs 'email-error') does not make two elements similar."""
        return {t for t in self.name_tokens if _ROLE_SYNONYMS.get(t, t) not in ROLE_WORDS}

    @property
    def role_tokens(self) -> frozenset[str]:
        """The element-kind words in the name: '#login-btn' -> {'button'}, 'email-error' -> {'error'}."""
        return frozenset(r for t in self.name_tokens if (r := _ROLE_SYNONYMS.get(t, t)) in ROLE_WORDS)

    def roles_with(self, tag: str | None) -> frozenset[str]:
        return self.role_tokens | ({TAG_ROLES[tag]} if tag in TAG_ROLES else frozenset())

    def keeps_role_of(self, old: "Locator", tag: str | None = None) -> bool:
        """True when this (new) locator is still every kind of element the old one named.
        `tag`: the new element's HTML tag when known ('button' counts as the 'button' kind, etc.)."""
        return old.role_tokens <= self.roles_with(tag)

    def similarity_to(self, old: "Locator", tag: str | None = None) -> int:
        """How well this candidate can replace `old` (0 = not at all): same kind is required; a shared subject
        word counts double; a shared control kind alone counts once."""
        if not self.keeps_role_of(old, tag):
            return 0
        return 2 * len(old.subject_tokens & self.subject_tokens) + len(old.role_tokens & self.roles_with(tag)
                                                                         & CONTROL_ROLES)

    def __str__(self) -> str:
        return self.source


def find_locator(text: str) -> Locator | None:
    """Finds the first locator expression in a text (error message, source code, ...)."""
    m = _EXPRESSION_RE.search(text or "")
    if not m:
        return None
    kind, value = m.groups()
    return Locator(TEST_ID, value) if kind == "getByTestId" else Locator.from_css(value)
