import { isoDateYearsAgo } from '../support/dates';
import { rules } from './rules';
import { users } from './users';

export interface Registration {
  firstName: string;
  lastName: string;
  /** YYYY-MM-DD */
  dateOfBirth: string;
  /** Country label as shown in the list. */
  country: string;
  /** The same country as the ISO code the API expects (the list's option value). */
  countryCode: string;
  postalCode: string;
  houseNumber: string;
  /** Used only when the postcode lookup leaves the field empty. */
  street: string;
  city: string;
  state: string;
  phone: string;
  email: string;
  password: string;
}

/**
 * A password that meets every rule at the minimum length: upper and lower case, a digit, a symbol and
 * exactly rules.passwordMinLength characters. Random, so it never appears in a data-leak list.
 */
export function buildPassword(length = rules.passwordMinLength): string {
  const random = Math.random().toString(36).slice(2).replace(/\d/g, '');
  return `Qa7!${random}zzzzzzzzzzzz`.slice(0, length);
}

/** Passwords that break exactly one rule each (all long enough). */
export const weakPasswords = {
  noUppercase: 'qa7!abcdef',
  noDigit: 'Qa!abcdefg',
  noSymbol: 'Qa7abcdefg',
};
/** Meets every rule but is on public data-leak lists, which the server checks. */
export const leakedPassword = 'Password1!';

/**
 * Test data builder: a valid new customer + only the fields the test cares about. Every call is a new,
 * unique account on the shared site (e2e-reg-<time>@example.com), never a demo account.
 * The default date of birth is one day past the minimum age, so a valid registration also checks that boundary.
 */
export function buildRegistration(overrides: Partial<Registration> = {}): Registration {
  const run = `${Date.now()}${Math.floor(Math.random() * 1000)}`;
  return {
    firstName: 'e2e',
    lastName: `Reg${run.slice(-6)}`,
    dateOfBirth: isoDateYearsAgo(rules.minCustomerAge, 1),
    country: 'Austria',
    countryCode: 'AT',
    postalCode: '1010',
    houseNumber: '1',
    street: 'Teststrasse',
    city: 'Vienna',
    state: 'Vienna',
    phone: '0612345678',
    email: `e2e-reg-${run}@example.com`,
    password: buildPassword(),
    ...overrides,
  };
}

/** An e-mail that is certainly registered (the configured customer); only used where registration must be refused. */
export const existingCustomerEmail = users.customers[0].email;
export const invalidRegistrationValues = {
  dateOfBirth: '15-05-1990',
  email: 'e2e-not-an-email',
  phone: 'abc123',
};
