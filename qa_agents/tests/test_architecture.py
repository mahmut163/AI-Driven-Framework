"""The package's dependency direction (qa_agents/README.md): core <- tools, llm <- agents <- orchestrator, evals.

A lower layer never imports a higher one, so core stays reusable and an agent can be tested without the pipeline.
"""
import re
import unittest
from pathlib import Path

from qa_agents.core.settings import Settings

PACKAGE = Path(__file__).resolve().parent.parent
IMPORT = re.compile(r"^\s*(?:from|import)\s+qa_agents\.(\w+)", re.M)

# layer -> the qa_agents sub-packages it may import (besides itself)
ALLOWED = {
    "core": set(),
    "tools": {"core"},
    "llm": {"core"},
    "agents": {"core", "tools", "llm"},
    "orchestrator": {"core", "tools", "llm", "agents"},
    "evals": {"core", "tools", "llm", "agents"},
}


class DependencyDirectionTests(unittest.TestCase):
    def test_no_layer_imports_a_higher_one(self):
        for layer, allowed in ALLOWED.items():
            for file in (PACKAGE / layer).rglob("*.py"):
                for imported in set(IMPORT.findall(file.read_text(encoding="utf-8"))) - {layer}:
                    with self.subTest(file=file.relative_to(PACKAGE).as_posix(), imports=imported):
                        self.assertIn(imported, allowed)


class TestCodeLayoutTests(unittest.TestCase):
    """The TypeScript side: test-support/ is shared by the UI and API tests, so it never depends on either."""
    TS_IMPORT = re.compile(r"""from '([^']+)'""")

    def test_test_support_imports_neither_ui_tests_nor_api_tests(self):
        settings = Settings.load()
        root = settings.paths.test_support
        for file in root.rglob("*.ts"):
            for spec in self.TS_IMPORT.findall(file.read_text(encoding="utf-8")):
                if not spec.startswith((".", "@test-support/")):
                    continue  # packages (@playwright/test, node:fs)
                resolved = settings.paths.ts_module(spec, file.parent).resolve()
                with self.subTest(file=file.relative_to(root).as_posix(), imports=spec):
                    self.assertTrue(resolved.is_relative_to(root.resolve()), f"{spec} leaves test-support/")


if __name__ == "__main__":
    unittest.main()
