import { defineConfig, devices } from '@playwright/test';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { newRunId, pruneRuns } from './test-support/shared/retention';
import { loadEnvFile } from './test-support/shared/env';

// Test accounts and secrets come from .env (git-ignored; see .env.example). Variables already set win.
loadEnvFile(join(__dirname, '.env'));

// Single source of truth: config/settings.json (the Python side reads the same file).
const settings = JSON.parse(readFileSync(join(__dirname, 'config', 'settings.json'), 'utf-8'));
// Everything a run produces goes under output/ (git-ignored), one folder per kind.
const paths: Record<string, string> = settings.paths;

const targetName: string = process.env.QA_TARGET ?? settings.default_target;
const target = settings.targets[targetName];
if (!target) {
  throw new Error(`Unknown target: ${targetName}. Defined targets: ${Object.keys(settings.targets).join(', ')}`);
}
// Workers and shared code (e.g. the session file path) read the target from here.
process.env.QA_TARGET = targetName;

// Environment selection, e.g. QA_ENV=with-bugs (config/settings.json -> environments). Defaults to base_url.
const environments: Record<string, string> = target.environments ?? {};
const envName = process.env.QA_ENV;
if (envName && !environments[envName]) {
  throw new Error(
    `Target '${targetName}' has no environment '${envName}'. Defined: ${Object.keys(environments).join(', ') || '-'}`,
  );
}
const baseURL: string = envName ? environments[envName] : target.base_url;
// Targets with a REST API (settings.json -> api_url / api_environments): tests prepare their data through it.
const apiEnvironments: Record<string, string> = target.api_environments ?? {};
const apiURL: string | undefined = envName ? apiEnvironments[envName] : target.api_url;
if (apiURL) process.env.QA_API_URL = apiURL;

// Every run writes to its own folder: two commands running at once never delete each other's traces/screenshots.
// Created in the main process; workers get the same value from the environment variable.
const isMainProcess = !process.env.TEST_WORKER_INDEX;
if (!process.env.QA_RUN_ID) process.env.QA_RUN_ID = newRunId();
const runId = process.env.QA_RUN_ID;
const resultsRoot = join(paths.test_results, targetName);
if (isMainProcess && !process.env.QA_RETENTION_DONE) {
  process.env.QA_RETENTION_DONE = '1';
  const { keep_runs, min_age_minutes } = settings.artifacts;
  pruneRuns(resultsRoot, keep_runs, min_age_minutes * 60_000);
}

const BROWSER_DEVICES: Record<string, string> = {
  chromium: 'Desktop Chrome',
  firefox: 'Desktop Firefox',
  webkit: 'Desktop Safari',
};
const browsers: string[] = (process.env.QA_BROWSERS ?? settings.playwright.browsers.join(','))
  .split(',')
  .map((b: string) => b.trim())
  .filter(Boolean);

// Default: the tests committed to the repo. The pipeline overrides these to run the agents' copy (output/workspace).
const specDir = process.env.QA_TEST_DIR ?? join(paths.ui_tests, targetName, 'specs');
const setupDir = process.env.QA_SETUP_DIR ?? join(paths.ui_tests, targetName, 'setup');
const authFile = join(paths.auth, `${targetName}.json`);
// settings.json -> targets.<target>.shared_session: false means no setup login; each test brings its own account.
const sharedSession = target.shared_session !== false;
// Shared code in the workers (session file, run archive) reads these instead of knowing the folder layout.
process.env.QA_AUTH_FILE = authFile;
process.env.QA_RUN_ARCHIVE_DIR = join(paths.run_archive, targetName);

// REST API tests (api-tests/<target>/specs): no browser and no login session, so a project of their own.
// Only for targets with an API, and not when the pipeline runs the agents' copy of the UI tests (QA_TEST_DIR).
const apiSpecDir = join(paths.api_tests.replace('{target}', targetName), 'specs');
const hasApiTests = Boolean(apiURL) && existsSync(apiSpecDir) && !process.env.QA_TEST_DIR;
// QA_LAYER=api|ui runs one layer only (npm run test:<target>:api / :ui); unset runs both.
// QA_LAYER=inventory runs only the screen inventory (npm run inventory:<target>): never part of a test run.
const layer = process.env.QA_LAYER ?? 'all';
if (!['all', 'api', 'ui', 'inventory'].includes(layer)) {
  throw new Error(`QA_LAYER must be api, ui or inventory, not '${layer}'`);
}
if (layer === 'api' && !hasApiTests) throw new Error(`Target '${targetName}' has no API tests (${apiSpecDir})`);
const runInventory = layer === 'inventory';
const runUi = layer === 'all' || layer === 'ui';
const runApi = (layer === 'all' || layer === 'api') && hasApiTests;
// Screen inventory: ui-tests/<target>/inventory/*.inventory.ts write JSON to output/inventory/<target>.
const inventoryDir = join(paths.ui_tests, targetName, 'inventory');
if (runInventory && !existsSync(inventoryDir))
  throw new Error(`Target '${targetName}' has no inventory (${inventoryDir})`);
process.env.QA_INVENTORY_DIR = join(paths.inventory, targetName);

// For local targets Playwright starts the app itself; remote targets go straight to the site.
function localWebServer() {
  const app = target.local_app;
  if (!app) return undefined;
  const version: string = process.env.QA_APP_VERSION ?? app.default_version;
  const python = process.env.QA_PYTHON ?? (process.platform === 'win32' ? 'python' : 'python3');
  return {
    command: `"${python}" -m http.server ${app.port} --bind ${app.host} --directory ${join(app.dir, version)}`,
    url: `${target.base_url}/login/`,
    reuseExistingServer: false,
    timeout: 15_000,
  };
}

export default defineConfig({
  // Remote sites may need longer per test (settings.json -> targets.<target>.timeouts.test_ms).
  timeout: Number(process.env.QA_TEST_TIMEOUT ?? target.timeouts?.test_ms ?? settings.runner.test_timeout_ms),
  // Remote sites may set their own timeouts for network latency (settings.json -> targets.<target>.timeouts).
  expect: { timeout: target.timeouts?.expect_ms ?? settings.playwright.expect_timeout_ms },
  workers: settings.playwright.workers,
  // Every test runs on its own: tests of one file are spread over the workers too, so a hidden order
  // dependency shows up as a failure instead of passing by luck.
  fullyParallel: settings.playwright.fully_parallel,
  // No retries: the pipeline's triage agent does the flaky analysis.
  retries: 0,
  // Outputs go to separate folders per target and run, so targets running in parallel in CI never collide.
  outputDir: join(resultsRoot, runId),
  reporter: [
    ['list'],
    // Compact summary of every run: qa_agents/cli/metrics.py computes flaky/trend metrics from it.
    ['./test-support/shared/reporters/run-archive.reporter.ts'],
    [
      'html',
      { open: 'never', outputFolder: process.env.PLAYWRIGHT_HTML_OUTPUT_DIR ?? join(paths.html_report, targetName) },
    ],
    ['junit', { outputFile: join(paths.reports, `junit-${targetName}.xml`) }],
  ],
  use: {
    baseURL,
    testIdAttribute: target.test_id_attribute,
    actionTimeout: target.timeouts?.action_ms ?? settings.playwright.action_timeout_ms,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    launchOptions: { slowMo: Number(process.env.QA_SLOW_MO ?? 0) },
  },
  projects: [
    ...(runUi
      ? [
          // Logs in once and saves the session; the browser projects depend on it.
          ...(sharedSession ? [{ name: 'setup', testDir: setupDir, testMatch: /.*\.setup\.ts/ }] : []),
          ...browsers.map((name) => {
            if (!BROWSER_DEVICES[name]) throw new Error(`Unsupported browser: ${name}`);
            return {
              name,
              testDir: specDir,
              use: { ...devices[BROWSER_DEVICES[name]], ...(sharedSession ? { storageState: authFile } : {}) },
              dependencies: sharedSession ? ['setup'] : [],
            };
          }),
        ]
      : []),
    ...(runApi ? [{ name: 'api', testDir: apiSpecDir }] : []),
    ...(runInventory
      ? [
          {
            name: 'inventory',
            testDir: inventoryDir,
            testMatch: /.*\.inventory\.ts/,
            use: { ...devices['Desktop Chrome'], ...(sharedSession ? { storageState: authFile } : {}) },
            dependencies: sharedSession ? ['setup'] : [],
          },
          ...(sharedSession ? [{ name: 'setup', testDir: setupDir, testMatch: /.*\.setup\.ts/ }] : []),
        ]
      : []),
  ],
  webServer: runUi || runInventory ? localWebServer() : undefined,
});
