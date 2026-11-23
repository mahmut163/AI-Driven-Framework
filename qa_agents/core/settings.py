"""Project settings. The single source of truth is config/settings.json."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from qa_agents.core.env import load_env_file

ROOT = Path(__file__).resolve().parents[2]  # qa_agents/core/settings.py -> repo root
SETTINGS_FILE = ROOT / "config" / "settings.json"


@dataclass(frozen=True)
class LocalApp:
    """A locally served test application (we control its versions)."""
    dir: Path
    default_version: str
    host: str
    port: int

    def version_dir(self, version: str) -> Path:
        return self.dir / version


@dataclass(frozen=True)
class DataReset:
    """A site that reloads its data on a fixed schedule (settings.json -> targets.<t>.data_reset).

    A run that starts just before the reset breaks halfway: ids change and carts/orders in flight disappear. So the
    runners wait until the reset window has passed. Same calculation in test-support/run.mjs (keep both identical).
    The window is [reset - guard_before_minutes, reset + settle_after_minutes]; the schedule counts in UTC minutes.
    """
    every_minutes: int
    at_minute: int
    guard_before_minutes: int
    settle_after_minutes: int

    def seconds_to_wait(self, now: datetime) -> float:
        """0 outside the reset window; otherwise the seconds until the site has settled after the reset."""
        position = (now.timestamp() / 60 - self.at_minute) % self.every_minutes  # minutes since the last reset
        if position < self.settle_after_minutes:
            return (self.settle_after_minutes - position) * 60
        if position > self.every_minutes - self.guard_before_minutes:
            return (self.every_minutes - position + self.settle_after_minutes) * 60
        return 0.0


@dataclass(frozen=True)
class Target:
    """An application under test: it has its own page objects, data and stories."""
    name: str
    description: str
    base_url: str
    test_id_attribute: str
    bug_project_key: str
    local_app: LocalApp | None
    environments: dict[str, str]  # environment name -> URL (e.g. prod, staging, with-bugs); empty means base_url only
    ready_marker: str | None = None  # precheck: text that must appear in the page's initial HTML
    # True: setup/auth.setup.ts logs in once with a shared account and the UI tests start with that session.
    # False: no shared session; every test that needs a login brings its own account (safe for parallel runs).
    shared_session: bool = True
    data_reset: DataReset | None = None
    # Exploration with the browser-use agent (qa_agents/cli/explore.py): allowed domains, step budget, screens.
    explore: dict | None = None

    @property
    def is_local(self) -> bool:
        return self.local_app is not None

    def url_for(self, environment: str | None) -> str:
        """URL of the selected environment; base_url when no environment is given."""
        if not environment:
            return self.base_url
        if environment not in self.environments:
            known = ", ".join(self.environments) or "none"
            raise ValueError(f"Target '{self.name}' has no environment '{environment}'. Defined: {known}")
        return self.environments[environment]


@dataclass(frozen=True)
class LLMSettings:
    mode: str
    model: str
    max_tokens: int
    max_retries: int


@dataclass(frozen=True)
class RunnerSettings:
    default_slow_mo_ms: int
    test_timeout_ms: int
    slow_mo_timeout_factor: int

    def test_timeout_for(self, slow_mo_ms: int) -> int:
        """In slow-mo every step takes longer, so the test time limit grows too."""
        return self.test_timeout_ms + slow_mo_ms * self.slow_mo_timeout_factor


@dataclass(frozen=True)
class PipelineSettings:
    max_rounds: int
    history_size: int
    triage_min_confidence: float  # agent verdicts below this are not applied; they go to a human


@dataclass(frozen=True)
class ArtifactSettings:
    keep_runs: int  # number of run folders kept under output/test-results/<target>/
    min_age_minutes: int  # younger folders are never deleted (another run may be writing)
    metrics_window: int  # number of recent runs used for flaky/trend metrics


@dataclass(frozen=True)
class PrecheckSettings:
    timeout_s: int


# tsconfig.json -> compilerOptions.paths: shared test code is imported as "@test-support/<target>/data/...".
TEST_SUPPORT_ALIAS = "@test-support/"


@dataclass(frozen=True)
class PathSettings:
    """Where things live. Sources are committed; everything under `output` is generated and git-ignored."""
    ui_tests: Path           # ui-tests/: Playwright UI tests per target
    test_support: Path       # test-support/: test data, API client and helpers shared by the UI and API tests
    api_tests_pattern: str   # "api-tests/{target}"
    page_registries: Path
    stories_pattern: str     # "test-design/{target}/stories"
    scenarios_pattern: str   # "test-design/{target}/scenarios"
    inventory_baselines_pattern: str  # "test-design/{target}/inventory": reviewed screen inventories
    output: Path
    workspace: Path
    auth: Path
    state: Path
    test_results: Path
    html_report: Path
    reports: Path
    evidence: Path
    run_archive: Path
    traces: Path
    inventory: Path          # output/inventory/<target>: the last screen inventory capture
    exploration: Path        # output/exploration/<target>: explorer reports
    eval_results: Path

    def stories(self, target: str) -> Path:
        """User stories (requirements) of a target: the generator's input."""
        return ROOT / self.stories_pattern.format(target=target)

    def ts_module(self, specifier: str, importing_dir: Path) -> Path:
        """File of a TypeScript import: relative ('../fixtures') or the tsconfig alias '@test-support/...'."""
        if specifier.startswith(TEST_SUPPORT_ALIAS):
            base = self.test_support / specifier[len(TEST_SUPPORT_ALIAS):]
        else:
            base = (importing_dir / specifier).resolve()
        return base / "index.ts" if base.is_dir() else base.with_suffix(".ts")

    def api_tests(self, target: str) -> Path:
        """Hand-written REST API tests of a target (api-tests/<target>/specs); empty for targets without an API."""
        return ROOT / self.api_tests_pattern.format(target=target)

    def inventory_baselines(self, target: str) -> Path:
        """Reviewed screen inventories of a target: what each screen is expected to offer."""
        return ROOT / self.inventory_baselines_pattern.format(target=target)

    def scenarios(self, target: str) -> Path:
        """Manual test scenarios of a target (one per automated test)."""
        return ROOT / self.scenarios_pattern.format(target=target)


@dataclass(frozen=True)
class EvalSettings:
    target: str
    trials: int
    thresholds: dict[str, float]


@dataclass(frozen=True)
class Settings:
    targets: dict[str, Target]
    default_target: str
    llm: LLMSettings
    runner: RunnerSettings
    pipeline: PipelineSettings
    artifacts: ArtifactSettings
    precheck: PrecheckSettings
    paths: PathSettings
    eval: EvalSettings
    prompt_versions: dict[str, str]
    browsers: list[str]
    _allowed_write_paths: dict[str, list[str]]
    _promotable_paths: list[str]

    def allowed_paths(self, role: str, target: str) -> list[str]:
        """Folders an agent (generator/healer) may write to for that target."""
        return [p.format(target=target) for p in self._allowed_write_paths[role]]

    def promotable_paths(self, target: str) -> list[str]:
        """Folders from which approved changes may be promoted from the workspace to the real repo."""
        return [p.format(target=target) for p in self._promotable_paths]

    def target(self, name: str | None = None) -> Target:
        return self.targets[name or self.default_target]

    @classmethod
    def load(cls, path: Path = SETTINGS_FILE) -> "Settings":
        load_env_file(ROOT / ".env")
        raw = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            targets={name: _target(name, t) for name, t in raw["targets"].items()},
            default_target=raw["default_target"],
            llm=LLMSettings(**raw["llm"]),
            runner=RunnerSettings(**raw["runner"]),
            pipeline=PipelineSettings(**raw["pipeline"]),
            artifacts=ArtifactSettings(**raw["artifacts"]),
            precheck=PrecheckSettings(**raw["precheck"]),
            paths=_paths(raw["paths"]),
            eval=EvalSettings(**raw["eval"]),
            prompt_versions=raw["prompt_versions"],
            browsers=raw["playwright"]["browsers"],
            _allowed_write_paths=raw["allowed_write_paths"],
            _promotable_paths=raw["promotable_paths"],
        )


def _paths(raw: dict) -> PathSettings:
    pattern_keys = ("stories", "scenarios", "api_tests", "inventory_baselines")
    patterns = {f"{k}_pattern": raw[k] for k in pattern_keys}
    folders = {k: ROOT / v for k, v in raw.items() if k not in pattern_keys}
    return PathSettings(**patterns, **folders)


def _data_reset(raw: dict | None) -> DataReset | None:
    if not raw:
        return None
    return DataReset(raw["every_minutes"], raw["at_minute"], raw["guard_before_minutes"], raw["settle_after_minutes"])


def _target(name: str, raw: dict) -> Target:
    app = raw.get("local_app")
    local_app = LocalApp(ROOT / app["dir"], app["default_version"], app["host"], app["port"]) if app else None
    return Target(name, raw["description"], raw["base_url"], raw["test_id_attribute"], raw["bug_project_key"], local_app,
                  raw.get("environments", {}), raw.get("ready_marker"), raw.get("shared_session", True),
                  _data_reset(raw.get("data_reset")), raw.get("explore"))
