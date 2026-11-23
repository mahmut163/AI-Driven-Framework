import { requireEnv } from '../../shared/env';

export interface User {
  email: string;
  password: string;
}

/** Test users come from the environment (.env locally, credentials in CI); no password lives in the code. */
export const users: Record<'standard', User> = {
  standard: {
    email: requireEnv('SHOPDEMO_USER_EMAIL'),
    password: requireEnv('SHOPDEMO_USER_PASSWORD'),
  },
};

/** A password that belongs to no user, for negative scenarios. */
export const invalidPassword = 'wrong-password';
