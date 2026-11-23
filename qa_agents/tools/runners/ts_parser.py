"""Lightweight parser for page object, component and spec files (used by the static runner).

Not a full TypeScript parser; it relies on the project's code conventions (CONTRIBUTING.md):
  - Locators are declared as fields:     readonly x = this.page.locator('...') / getByTestId('...')
  - Components are declared as fields:   readonly header = new HeaderComponent(this.page);
  - Methods are indented by 2 spaces and use other members via this.<name>
  - Tests are test('...', [{ tag }], async ({ ... }) => { ... }); or setup(...) blocks
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from qa_agents.core.locators import Locator, find_locator

_FIELD_RE = re.compile(r"readonly (\w+)\s*=\s*this\.page\.((?:locator|getByTestId)\('[^']+'\))")
# Any other readonly field: a locator built from another one or from a role/label query
# (this.table.getByTestId(...), this.page.getByRole(...)). Known by name; not traced for self-heal.
_ANY_FIELD_RE = re.compile(r"^  readonly (\w+)\s*=", re.M)
_COMPONENT_FIELD_RE = re.compile(r"readonly (\w+)\s*=\s*new (\w+)\(this\.page\)")
_METHOD_RE = re.compile(r"^  (?:async )?(\w+)\([^)]*\)[^{\n]*\{\n(.*?)^  \}", re.M | re.S)
_MEMBER_REF_RE = re.compile(r"this\.(\w+)(?:\.(\w+))?")
_TEST_RE = re.compile(
    r"^(?P<indent> *)(?:test|setup)\('(?P<title>.+?)',(?P<options> \{[^}]*\},)? async \(\{[^}]*\}\) => \{\n"
    r"(?P<body>.*?)^(?P=indent)\}\);", re.M | re.S)
# The same declaration as Prettier wraps it when it is longer than the print width:
#   test(
#     'title',
#     { tag: '@smoke' },
#     async ({ page }) => {
#       ...
#     },
#   );
_WRAPPED_TEST_RE = re.compile(
    r"^(?P<indent> *)(?:test|setup)\(\n\s*'(?P<title>.+?)',\n(?P<options>\s*\{[^}]*\},\n)?"
    r"\s*async \(\{[^}]*\}\) => \{\n(?P<body>.*?)^(?P=indent)  \},\n(?P=indent)\);", re.M | re.S)
_BEFORE_EACH_RE = re.compile(r"^(?P<indent> *)test\.beforeEach\(async \(\{[^}]*\}\) => \{\n(?P<body>.*?)^(?P=indent)\}\);",
                             re.M | re.S)
_DESCRIBE_RE = re.compile(r"test\.describe\('[^']*',(?: (\{[^}]*\}),)? \(\) => \{")
_TAG_RE = re.compile(r"@[\w-]+")

ModelLibrary = dict[str, "PageObjectModel"]  # class name -> model


@dataclass
class PageObjectModel:
    fields: dict[str, Locator] = field(default_factory=dict)
    methods: dict[str, list[tuple[str, str]]] = field(default_factory=dict)
    components: dict[str, str] = field(default_factory=dict)  # field name -> component class
    other_fields: set[str] = field(default_factory=set)       # fields whose locator is not a simple expression

    @property
    def members(self) -> set[str]:
        """Every member a test may use (fields, methods, components and the inherited open())."""
        return {*self.fields, *self.methods, *self.components, *self.other_fields, "open"}

    def locators_used_by(self, member: str, sub: str | None = None, library: ModelLibrary | None = None,
                         _seen: set | None = None) -> list[Locator]:
        """Locators a member (field, method or component.member) uses, directly or indirectly, in order of use."""
        library = library or {}
        if member in self.components:
            component = library.get(self.components[member])
            return component.locators_used_by(sub, None, library) if component and sub else []
        if member in self.fields:
            return [self.fields[member]]
        seen = _seen if _seen is not None else set()
        used: list[Locator] = []
        for ref, ref_sub in self.methods.get(member, []):
            key = (ref, ref_sub)
            if key not in seen:
                seen.add(key)
                used += self.locators_used_by(ref, ref_sub or None, library, seen)
        return used


@dataclass(frozen=True)
class SpecTest:
    title: str
    body: str
    tags: frozenset[str] = frozenset()


def parse_page_object(source: str) -> PageObjectModel:
    model = PageObjectModel()
    for name, expression in _FIELD_RE.findall(source):
        model.fields[name] = find_locator(expression)
    for name, cls in _COMPONENT_FIELD_RE.findall(source):
        model.components[name] = cls
    model.other_fields = {n for n in _ANY_FIELD_RE.findall(source)} - set(model.fields) - set(model.components)
    for name, body in _METHOD_RE.findall(source):
        model.methods[name] = [(ref, sub) for ref, sub in _MEMBER_REF_RE.findall(body) if ref != "page"]
    return model


def parse_spec(source: str) -> list[SpecTest]:
    """Returns the tests; the beforeEach body is prepended to each test and describe tags are added to each."""
    before_each = "\n".join(m.group("body") for m in _BEFORE_EACH_RE.finditer(source))
    describe = _DESCRIBE_RE.search(source)
    suite_tags = set(_TAG_RE.findall(describe.group(1) or "")) if describe else set()
    return [
        SpecTest(m.group("title"), f"{before_each}\n{m.group('body')}",
                 frozenset(suite_tags | set(_TAG_RE.findall(m.group("options") or ""))))
        for m in sorted([*_TEST_RE.finditer(source), *_WRAPPED_TEST_RE.finditer(source)], key=lambda m: m.start())
    ]
