import { test, expect, endpoints, bearer } from '../fixtures';
import { status, apiMessages } from '../api-messages';
import { rules } from '@test-support/toolshop/data/rules';
import { brokenSessionToken, wrongPasswordFor } from '@test-support/toolshop/data/users';

test.describe('Login and session (API)', { tag: ['@api', '@regression'] }, () => {
  test('a customer gets a bearer token for the right password', { tag: '@smoke' }, async ({ api, customer }) => {
    const response = await api.post(endpoints.login, { data: { email: customer.email, password: customer.password } });
    expect(response.status()).toBe(status.ok);
    const body = await response.json();
    expect(body.access_token).toEqual(expect.any(String));
    expect(body.token_type).toBe('bearer');
    expect(body.expires_in).toBeGreaterThan(0);
  });

  test('a wrong password is refused with 401', async ({ api, customer }) => {
    const response = await api.post(endpoints.login, {
      data: { email: customer.email, password: wrongPasswordFor(customer.password) },
    });
    expect(response.status()).toBe(status.unauthorized);
    expect((await response.json()).error).toBe(apiMessages.unauthorized);
  });

  test('an empty login request is refused with 401', async ({ api }) => {
    const response = await api.post(endpoints.login, { data: {} });
    expect(response.status()).toBe(status.unauthorized);
    expect((await response.json()).error).toBe(apiMessages.invalidLoginRequest);
  });

  test('three wrong passwords lock the account with 423, even for the right password', async ({ api, customer }) => {
    for (let attempt = 1; attempt <= rules.maxFailedLogins; attempt++) {
      const wrong = await api.post(endpoints.login, {
        data: { email: customer.email, password: wrongPasswordFor(customer.password) },
      });
      expect(wrong.status(), `attempt ${attempt}`).toBe(status.unauthorized);
    }
    const locked = await api.post(endpoints.login, { data: { email: customer.email, password: customer.password } });
    expect(locked.status()).toBe(status.locked);
    expect((await locked.json()).error).toBe(apiMessages.accountLocked);
  });

  test('two wrong passwords do not lock the account', async ({ api, customer }) => {
    for (let attempt = 1; attempt < rules.maxFailedLogins; attempt++) {
      await api.post(endpoints.login, {
        data: { email: customer.email, password: wrongPasswordFor(customer.password) },
      });
    }
    const response = await api.post(endpoints.login, { data: { email: customer.email, password: customer.password } });
    expect(response.status()).toBe(status.ok);
  });

  test('the token opens the profile of its own customer', async ({ api, customer }) => {
    const response = await api.get(endpoints.me, { headers: bearer(customer.token) });
    expect(response.status()).toBe(status.ok);
    const me = await response.json();
    expect(me).toMatchObject({ email: customer.email, first_name: customer.firstName, last_name: customer.lastName });
    expect(me).not.toHaveProperty('password');
  });

  test('the profile without a token is refused with 401', async ({ api }) => {
    const response = await api.get(endpoints.me);
    expect(response.status()).toBe(status.unauthorized);
    expect((await response.json()).message).toBe(apiMessages.unauthorized);
  });

  test('the profile with a broken token is refused with 401', async ({ api }) => {
    const response = await api.get(endpoints.me, { headers: bearer(brokenSessionToken) });
    expect(response.status()).toBe(status.unauthorized);
  });
});
