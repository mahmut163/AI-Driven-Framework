import { requireEnv } from '../../shared/env';

export interface User {
  email: string;
  password: string;
  name: string;
}

/**
 * Customer accounts come from the environment (.env locally, credentials in CI); no password lives in the code.
 * TOOLSHOP_CUSTOMER_EMAIL / _PASSWORD / _NAME is required; TOOLSHOP_CUSTOMER2_*, TOOLSHOP_CUSTOMER3_*, ... are
 * optional spares. The site is shared and locks an account after 3 wrong passwords by anyone, so
 * LoginPage.loginWithAvailableAccount moves on to the next account when one is locked.
 */
function customersFromEnv(): User[] {
  const customers: User[] = [];
  for (let n = 1; ; n++) {
    const prefix = n === 1 ? 'TOOLSHOP_CUSTOMER' : `TOOLSHOP_CUSTOMER${n}`;
    if (!process.env[`${prefix}_EMAIL`]) break;
    customers.push({
      email: requireEnv(`${prefix}_EMAIL`),
      password: requireEnv(`${prefix}_PASSWORD`),
      name: requireEnv(`${prefix}_NAME`),
    });
  }
  if (customers.length === 0) requireEnv('TOOLSHOP_CUSTOMER_EMAIL'); // throws with the setup hint
  return customers;
}

export const users: { customers: User[] } = { customers: customersFromEnv() };

/**
 * Failed-login tests use an account that does NOT exist on the site; locking demo accounts would affect these
 * tests and everyone using the site.
 */
export const unknownUser = { email: 'no-such-user@example.com', password: 'wrong-password-123' };

/** Email addresses the login form must refuse as badly formatted (checked in the browser, nothing is sent). */
export const invalidLoginEmails = ['e2e-no-at-sign', 'e2e@', '@example.com', 'e2e user@example.com'];

/** A classic SQL injection; the server must treat it as an ordinary wrong password. */
export const sqlInjectionPassword = "' OR '1'='1";

/** A session token that is not a valid token at all (as if tampered with or corrupted). */
export const brokenSessionToken = 'e2e-not-a-real-token';

/** A wrong password for an account: the real one with extra characters, so it is never right by chance. */
export function wrongPasswordFor(password: string): string {
  return `${password}-wrong`;
}
