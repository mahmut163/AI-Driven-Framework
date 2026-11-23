import { test, expect, endpoints } from '../fixtures';
import { status, apiMessages, requiredRegistrationFields } from '../api-messages';
import { registrationPayload } from '@test-support/toolshop/api/toolshop-api';
import { buildRegistration, leakedPassword, weakPasswords } from '@test-support/toolshop/data/registration';
import { knownBugs } from '@test-support/toolshop/data/known-bugs';
import { rules } from '@test-support/toolshop/data/rules';
import { isoDateYearsAgo } from '@test-support/toolshop/support/dates';

test.describe('Customer registration (API)', { tag: ['@api', '@regression'] }, () => {
  test('a valid registration creates the customer with 201', { tag: '@smoke' }, async ({ api }) => {
    const customer = buildRegistration();
    const response = await api.post(endpoints.register, { data: registrationPayload(customer) });
    expect(response.status()).toBe(status.created);
    const created = await response.json();
    expect(created).toMatchObject({ email: customer.email, first_name: customer.firstName });
    expect(created.id).toEqual(expect.any(String));
    expect(created).not.toHaveProperty('password');
  });

  test('an empty registration names every required field with 422', async ({ api }) => {
    const response = await api.post(endpoints.register, { data: {} });
    expect(response.status()).toBe(status.unprocessable);
    const errors = await response.json();
    for (const field of requiredRegistrationFields) expect(errors, field).toHaveProperty(field);
  });

  test('an email that is already registered is refused with 409 Conflict', async ({ api, customer }) => {
    const twin = buildRegistration({ email: customer.email });
    const response = await api.post(endpoints.register, { data: registrationPayload(twin) });
    expect(response.status()).toBe(status.conflict);
    expect((await response.json()).email).toContain(apiMessages.emailTaken);
  });

  test('a password without an upper-case letter is refused with 422', async ({ api }) => {
    const customer = buildRegistration({ password: weakPasswords.noUppercase });
    const response = await api.post(endpoints.register, { data: registrationPayload(customer) });
    expect(response.status()).toBe(status.unprocessable);
    expect(await response.json()).toHaveProperty('password');
  });

  test('a password without a digit is refused with 422', async ({ api }) => {
    const customer = buildRegistration({ password: weakPasswords.noDigit });
    const response = await api.post(endpoints.register, { data: registrationPayload(customer) });
    expect(response.status()).toBe(status.unprocessable);
    expect(await response.json()).toHaveProperty('password');
  });

  test('a password without a symbol is refused with 422', async ({ api }) => {
    const customer = buildRegistration({ password: weakPasswords.noSymbol });
    const response = await api.post(endpoints.register, { data: registrationPayload(customer) });
    expect(response.status()).toBe(status.unprocessable);
    expect(await response.json()).toHaveProperty('password');
  });

  test('a password from a data leak is refused with 422', async ({ api }) => {
    const customer = buildRegistration({ password: leakedPassword });
    const response = await api.post(endpoints.register, { data: registrationPayload(customer) });
    expect(response.status()).toBe(status.unprocessable);
    expect((await response.json()).password).toContain(apiMessages.passwordLeaked);
  });

  test('a customer younger than the minimum age is refused with 422', async ({ api }) => {
    const customer = buildRegistration({ dateOfBirth: isoDateYearsAgo(rules.minCustomerAge - 1) });
    const response = await api.post(endpoints.register, { data: registrationPayload(customer) });
    expect(response.status()).toBe(status.unprocessable);
    expect((await response.json()).dob).toContain(apiMessages.tooYoung);
  });

  test('a customer who turns 18 today can register', async ({ api }) => {
    test.fail(true, knownBugs.eighteenthBirthdayRejected);
    const customer = buildRegistration({ dateOfBirth: isoDateYearsAgo(rules.minCustomerAge) });
    const response = await api.post(endpoints.register, { data: registrationPayload(customer) });
    expect(response.status()).toBe(status.created);
  });

  test('a customer at the maximum age is refused with 422', async ({ api }) => {
    test.fail(true, knownBugs.maximumAgeNotEnforced);
    const customer = buildRegistration({ dateOfBirth: isoDateYearsAgo(rules.maxCustomerAge, 1) });
    const response = await api.post(endpoints.register, { data: registrationPayload(customer) });
    expect(response.status()).toBe(status.unprocessable);
    expect((await response.json()).dob).toContain(apiMessages.tooOld);
  });

  test('a last name longer than the limit is refused with 422', async ({ api }) => {
    const customer = buildRegistration({ lastName: 'e'.repeat(rules.lastNameMaxLength + 1) });
    const response = await api.post(endpoints.register, { data: registrationPayload(customer) });
    expect(response.status()).toBe(status.unprocessable);
    expect(await response.json()).toHaveProperty('last_name');
  });
});
