// Runs Playwright for one target, the same on Windows, macOS and Linux (no cross-env needed).
//
//   node test-support/run.mjs <target> [--env=<environment>] [--browsers=a,b] [--layer=api|ui] [any Playwright option or filter]
//
// The npm scripts in package.json call this, e.g.:
//   npm run test:toolshop                        every toolshop test (UI + API)
//   npm run test:toolshop:api                    only the REST API tests (no browser)
//   npm run test:toolshop:ui                     only the UI tests
//   npm run test:toolshop -- login               only files matching "login"
//   npm run test:toolshop -- --headed --workers=3
//   npm run test:toolshop:with-bugs              the deliberately broken environment
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';

const [target, ...rest] = process.argv.slice(2);
if (!target || target.startsWith('-')) {
  console.error(
    'Usage: node test-support/run.mjs <target> [--env=<name>] [--browsers=a,b] [--layer=api|ui] [playwright options]',
  );
  process.exit(2);
}

const env = { ...process.env, QA_TARGET: target };
const playwrightArgs = [];
for (const arg of rest) {
  if (arg.startsWith('--env=')) env.QA_ENV = arg.slice('--env='.length);
  else if (arg.startsWith('--browsers=')) env.QA_BROWSERS = arg.slice('--browsers='.length);
  else if (arg.startsWith('--layer=')) env.QA_LAYER = arg.slice('--layer='.length);
  else playwrightArgs.push(arg);
}

await waitForDataReset(target);

const result = spawnSync('npx', ['playwright', 'test', ...playwrightArgs], { stdio: 'inherit', env, shell: true });
process.exit(result.status ?? 1);

/**
 * Some sites reload their data on a schedule (settings.json -> targets.<t>.data_reset; toolshop: every hour on the
 * hour). A run started just before the reload breaks halfway: ids change, carts and orders in flight disappear.
 * Waits until the reload window has passed. Same calculation as DataReset.seconds_to_wait in
 * qa_agents/core/settings.py (keep both identical). QA_IGNORE_DATA_RESET=1 skips the wait.
 */
async function waitForDataReset(targetName) {
  const settings = JSON.parse(readFileSync(new URL('../config/settings.json', import.meta.url), 'utf-8'));
  const reset = settings.targets[targetName]?.data_reset;
  if (!reset || process.env.QA_IGNORE_DATA_RESET === '1') return;
  const seconds = secondsToWait(reset, Date.now());
  if (seconds <= 0) return;
  console.log(
    `${targetName} reloads its data on the hour; waiting ${Math.round(seconds)} s until the reload has settled ` +
      '(a run across it breaks halfway; QA_IGNORE_DATA_RESET=1 skips this).',
  );
  await new Promise((resolve) => setTimeout(resolve, seconds * 1000));
}

function secondsToWait(reset, nowMs) {
  const minutes = nowMs / 60_000 - reset.at_minute;
  const position = ((minutes % reset.every_minutes) + reset.every_minutes) % reset.every_minutes;
  if (position < reset.settle_after_minutes) return (reset.settle_after_minutes - position) * 60;
  if (position > reset.every_minutes - reset.guard_before_minutes) {
    return (reset.every_minutes - position + reset.settle_after_minutes) * 60;
  }
  return 0;
}
