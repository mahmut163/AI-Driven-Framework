"""Page registry: page object and component files, fixture names and (for local targets) application pages.

Each target's registry lives in config/pages/<target>.json; no page names are hard-coded.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from qa_agents.core.locators import Locator


@dataclass(frozen=True)
class PageSpec:
    name: str                # class name
    file: str                # path relative to the repo root
    fixture: str | None      # component'lerde None
    routes: tuple[str, ...]  # yerel uygulamadaki sayfalar

    @property
    def is_component(self) -> bool:
        return self.fixture is None


def _spec(raw: dict, component: bool) -> PageSpec:
    return PageSpec(raw["name"], raw["file"], None if component else raw["fixture"], tuple(raw.get("routes", ())))


class PageRegistry:
    def __init__(self, target: str, pages: list[PageSpec], components: list[PageSpec]) -> None:
        self.target = target
        self.pages = pages
        self.components = components
        self._by_fixture = {p.fixture: p for p in pages}

    @classmethod
    def load(cls, folder: Path, target: str) -> "PageRegistry":
        raw = json.loads((folder / f"{target}.json").read_text(encoding="utf-8"))
        return cls(target,
                   [_spec(p, component=False) for p in raw["pages"]],
                   [_spec(c, component=True) for c in raw.get("components", [])])

    @property
    def fixtures(self) -> list[str]:
        return list(self._by_fixture)

    @property
    def all_specs(self) -> list[PageSpec]:
        return self.pages + self.components

    def by_fixture(self, fixture: str) -> PageSpec:
        return self._by_fixture[fixture]

    def find_by_locator(self, root: Path, locator: Locator) -> PageSpec | None:
        """Finds the page object or component declaring the locator (root: where the files live)."""
        expression = f"this.page.{locator.source}"
        for spec in self.all_specs:
            file = root / spec.file
            if file.exists() and expression in file.read_text(encoding="utf-8"):
                return spec
        return None

    @staticmethod
    def html_for(spec: PageSpec, app_dir: Path) -> str:
        """HTML of the local application pages a page object corresponds to."""
        return "\n".join((app_dir / route / "index.html").read_text(encoding="utf-8") for route in spec.routes)
