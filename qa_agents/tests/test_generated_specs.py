"""Pre-compile consistency check of the tests the mock generator writes for each target.

Finds errors that can be caught before running against a remote site (toolshop):
  - Is every fixture member the test uses (component members included) defined?
  - Is every imported symbol exported by its module?
  - Do the quality gates (assertions, coverage, forbidden patterns) pass?
  - Tag rules: every test @regression, critical-path tests @smoke.
"""
import re
import unittest

from qa_agents.agents.generator import mock as generator_mock
from qa_agents.core.models import Story
from qa_agents.core.quality_gates import check_generated_tests
from qa_agents.core.settings import ROOT, Settings
from qa_agents.tools.page_registry import PageRegistry
from qa_agents.tools.runners.ts_parser import parse_page_object, parse_spec

settings = Settings.load()
_IMPORT_RE = re.compile(r"import \{ ([^}]+) \} from '([^']+)';")


def _exported_symbols(module_file) -> set[str]:
    source = module_file.read_text(encoding="utf-8")
    named = set(re.findall(r"export (?:const|function|interface|type|class|async function) (\w+)", source))
    for group in re.findall(r"export \{([^}]+)\}", source):
        named |= {name.strip() for name in group.split(",")}
    return named


class GeneratedSpecConsistencyTests(unittest.TestCase):
    def test_generated_specs_only_use_existing_members_and_exports(self):
        for target in settings.targets:
            registry = PageRegistry.load(settings.paths.page_registries, target)
            library = {c.name: parse_page_object((ROOT / c.file).read_text(encoding="utf-8")) for c in registry.components}
            models = {p.fixture: parse_page_object((ROOT / p.file).read_text(encoding="utf-8")) for p in registry.pages}
            usage_re = re.compile(rf"\b({'|'.join(registry.fixtures)})\.(\w+)(?:\.(\w+))?")
            specs_dir = settings.paths.ui_tests / target / "specs"

            for story in Story.load_all(settings.paths.stories(target), target).values():
                with self.subTest(target=target, story=story.id):
                    output = generator_mock.respond(story.to_task())
                    checks = check_generated_tests(list(story.acceptance_criteria), output,
                                                   settings.allowed_paths("generator", target))
                    self.assertEqual([c.name for c in checks if not c.passed], [])

                    content = output["files"][0]["content"]
                    for test in parse_spec(content):
                        self.assertIn("@regression", test.tags, test.title)
                        for fixture, member, sub in usage_re.findall(test.body):
                            model = models[fixture]
                            if member in model.components:
                                component = library[model.components[member]]
                                self.assertIn(sub, component.members,
                                                f"{target}: {fixture}.{member}.{sub} is not defined ({test.title})")
                                continue
                            self.assertIn(member, model.members,
                                            f"{target}: {fixture}.{member} is not defined ({test.title})")

                    for symbols, module in _IMPORT_RE.findall(content):
                        module_file = settings.paths.ts_module(module, specs_dir)
                        exported = _exported_symbols(module_file)
                        for symbol in (s.strip() for s in symbols.split(",")):
                            self.assertIn(symbol, exported, f"{target}: {symbol} is not exported by {module}")

    def test_specs_on_disk_are_what_their_stories_generate(self):
        # A fix made only in a spec is lost the next time the story is generated (2026-11-20: the after-order wait in
        # checkout.spec.ts disappeared that way). Fix the template, then regenerate. Whitespace, commas and
        # semicolons are ignored: the formatter (prettier) changes those.
        normalize = lambda code: re.sub(r"[\s,;]", "", code)  # noqa: E731
        for target in settings.targets:
            for story in Story.load_all(settings.paths.stories(target), target).values():
                generated = generator_mock.respond(story.to_task())["files"]
                if not generated:
                    continue
                on_disk = ROOT / generated[0]["path"]
                if not on_disk.exists():
                    continue  # not committed: the pipeline writes it at run time (shopdemo)
                with self.subTest(target=target, story=story.id):
                    self.assertEqual(normalize(generated[0]["content"]), normalize(on_disk.read_text(encoding="utf-8")),
                                     f"{on_disk.name} differs from what story '{story.id}' generates: "
                                     "change the template, not only the spec")

    def test_each_target_has_smoke_tests_on_the_critical_path(self):
        for target in settings.targets:
            with self.subTest(target=target):
                smoke = [t.title for story in Story.load_all(settings.paths.stories(target), target).values()
                         for t in parse_spec(generator_mock.respond(story.to_task())["files"][0]["content"])
                         if "@smoke" in t.tags]
                self.assertGreaterEqual(len(smoke), 3, smoke)


if __name__ == "__main__":
    unittest.main()
