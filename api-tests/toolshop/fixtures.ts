import { test as base, expect, request, type APIRequestContext } from '@playwright/test';
import { requireEnv } from '@test-support/shared/env';
import { ToolshopApi } from '@test-support/toolshop/api/toolshop-api';
import { buildRegistration, type Registration } from '@test-support/toolshop/data/registration';
import { endpoints } from './endpoints';

/**
 * Fixtures of the API tests. Test data and the set-up client are shared with the UI tests (test-support/toolshop/data,
 * test-support/toolshop/api), so both layers check the same facts.
 */
type ApiFixtures = {
  /** Raw HTTP client of the API under test: every status code and body is the test's to check. */
  api: APIRequestContext;
  /** Set-up helper that throws "Test data setup failed" when preparing data goes wrong (never the subject). */
  setup: ToolshopApi;
  /** A new e2e customer, registered and logged in through the API; its token is in `token`. */
  customer: Registration & { token: string };
};

export const test = base.extend<ApiFixtures>({
  // eslint-disable-next-line no-empty-pattern -- Playwright fixtures must destructure their dependencies
  api: async ({}, use) => {
    const api = await request.newContext({
      baseURL: requireEnv('QA_API_URL'),
      extraHTTPHeaders: { Accept: 'application/json' },
    });
    await use(api);
    await api.dispose();
  },
  // eslint-disable-next-line no-empty-pattern -- Playwright fixtures must destructure their dependencies
  setup: async ({}, use) => {
    const setup = await ToolshopApi.create();
    await use(setup);
    await setup.dispose();
  },
  customer: async ({ setup }, use) => {
    const customer = buildRegistration();
    await setup.registerCustomer(customer);
    await use({ ...customer, token: await setup.loginToken(customer.email, customer.password) });
  },
});

export { expect, endpoints };

/** Authorization header for a customer's token. */
export function bearer(token: string): Record<string, string> {
  return { Authorization: `Bearer ${token}` };
}
