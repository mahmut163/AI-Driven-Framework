import { test as base, type Page, type Request, type TestInfo } from '@playwright/test';
import { mask } from '@test-support/shared/mask';

export { expect } from '@playwright/test';

/** Attachment name under which the pipeline finds the page HTML of failed tests. */
export const DOM_SNAPSHOT_ATTACHMENT = 'dom-snapshot';
/** Elements (id / test id) visible at the moment of failure, so self-heal never binds to a hidden element. */
export const VISIBLE_ELEMENTS_ATTACHMENT = 'visible-elements';
/** Annotation type of non-failing findings (same as qa_agents/tools/runners/playwright_runner.py). */
export const FINDING_ANNOTATION = 'finding';
/**
 * Annotation type of API requests that were still unanswered (or failed) when a test failed (same as
 * qa_agents/tools/runners/playwright_runner.py). It turns "element not found" into "the API did not answer".
 */
export const UNANSWERED_ANNOTATION = 'unanswered-api-request';
/** A request open this long when the test fails counts as unanswered (normal answers take well under a second). */
const UNANSWERED_AFTER_MS = 5_000;
/** At most this many findings per test, so a noisy page does not flood the report. */
const MAX_FINDINGS_PER_TEST = 10;

/**
 * Session file: auth.setup.ts logs in once and saves it here; other tests start with this session.
 * playwright.config.ts sets the path (settings.json -> paths.auth / <target>.json).
 */
export function authStatePath(): string {
  const path = process.env.QA_AUTH_FILE;
  if (!path) throw new Error('QA_AUTH_FILE is not set; run the tests through playwright.config.ts');
  return path;
}

/** For tests that must start without a session (login tests): `test.use(anonymous);` */
export const anonymous = { storageState: { cookies: [], origins: [] } };

/**
 * Collects problems that show up on the page but that the test itself does not check: uncaught JS errors,
 * console.error and 5xx responses. The test does NOT fail; the finding goes to the report's "check manually" list.
 */
function watchFindings(page: Page): () => string[] {
  const found = new Set<string>();
  const add = (text: string) => {
    if (found.size < MAX_FINDINGS_PER_TEST) found.add(mask(text.replace(/\s+/g, ' ').trim()).slice(0, 300));
  };
  page.on('pageerror', (error) => add(`JS error: ${error.message}`));
  page.on('console', (msg) => {
    if (msg.type() === 'error') add(`Console error: ${msg.text()}`);
  });
  page.on('response', (response) => {
    if (response.status() >= 500) {
      const url = new URL(response.url());
      add(`HTTP ${response.status()}: ${response.request().method()} ${url.pathname}`); // the query string is never written
    }
  });
  return () => [...found];
}

/**
 * Watches the requests to the target's API (QA_API_URL). When a test fails, the requests that never got an answer,
 * or failed on the network, explain the failure better than the locator that timed out while waiting for them.
 */
function watchApi(page: Page): () => string[] {
  const apiUrl = process.env.QA_API_URL;
  if (!apiUrl) return () => [];
  const apiHost = new URL(apiUrl).host;
  const open = new Map<Request, number>();
  const failed: string[] = [];
  const label = (request: Request) => `${request.method()} ${new URL(request.url()).pathname}`; // never the query
  const isApi = (request: Request) => request.method() !== 'OPTIONS' && new URL(request.url()).host === apiHost;
  page.on('request', (request) => {
    if (isApi(request)) open.set(request, Date.now());
  });
  page.on('requestfinished', (request) => open.delete(request));
  page.on('requestfailed', (request) => {
    if (!open.delete(request)) return;
    const reason = request.failure()?.errorText ?? 'failed';
    // Leaving a page cancels its requests; that is the test moving on, not the API failing.
    if (!reason.includes('ERR_ABORTED')) failed.push(`${label(request)} failed on the network (${reason})`);
  });
  return () => {
    const now = Date.now();
    const unanswered = [...open]
      .filter(([, started]) => now - started >= UNANSWERED_AFTER_MS)
      .map(([request, started]) => `${label(request)} got no answer in ${Math.round((now - started) / 1000)} s`);
    return [...unanswered, ...failed];
  };
}

async function attachDomOnFailure(page: Page, testInfo: TestInfo): Promise<void> {
  if (testInfo.status === testInfo.expectedStatus || page.isClosed()) return;
  const html = await page.content().catch(() => '');
  if (html) await testInfo.attach(DOM_SNAPSHOT_ATTACHMENT, { body: html, contentType: 'text/html' });
  // The HTML also holds hidden elements (e.g. earlier wizard steps). Only the browser knows visibility.
  const testIdAttribute = testInfo.project.use.testIdAttribute ?? 'data-testid';
  const visible = await page
    .evaluate((attr) => {
      const out: { id?: string; testId?: string }[] = [];
      for (const el of document.querySelectorAll(`[id], [${attr}]`)) {
        if (!(el as HTMLElement).checkVisibility?.()) continue;
        out.push({ id: el.id || undefined, testId: el.getAttribute(attr) ?? undefined });
      }
      return out;
    }, testIdAttribute)
    .catch(() => null);
  if (visible) {
    await testInfo.attach(VISIBLE_ELEMENTS_ATTACHMENT, {
      body: JSON.stringify(visible),
      contentType: 'application/json',
    });
  }
}

/**
 * Base of every target's fixtures. Runs automatically in every test:
 *  - On failure, attaches the page's current HTML (the triage and self-heal agents look at this real DOM).
 *  - Adds non-failing findings as annotations (the Python runner and the run archive read them).
 *  - On failure, names the API requests that got no answer: then the environment failed, not the test.
 */
export const test = base.extend<{ evidence: void }>({
  evidence: [
    async ({ page }, use, testInfo) => {
      const findings = watchFindings(page);
      const unansweredApiRequests = watchApi(page);
      await use();
      for (const description of findings()) {
        testInfo.annotations.push({ type: FINDING_ANNOTATION, description });
      }
      if (testInfo.status !== testInfo.expectedStatus) {
        for (const description of unansweredApiRequests()) {
          testInfo.annotations.push({ type: UNANSWERED_ANNOTATION, description });
          console.log(`API did not answer: ${description}`); // shown with the failure in the console report
        }
      }
      await attachDomOnFailure(page, testInfo);
    },
    { auto: true },
  ],
});
