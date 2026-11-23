import { expect, type Page } from '@playwright/test';
import type { Registration } from '@test-support/toolshop/data/registration';
import { routes } from '@test-support/toolshop/data/navigation';
import type { LoginPage } from '../pages/login.page';
import type { RegisterPage } from '../pages/register.page';

/**
 * Steps that several end-to-end journeys share. They go through the screens only (no API shortcuts): in an
 * end-to-end test the way there is part of what is tested.
 */

/** A new visitor registers with the form; the site sends them to the login page. */
export async function registerThroughTheForm(
  page: Page,
  registerPage: RegisterPage,
  customer: Registration,
): Promise<void> {
  await registerPage.open();
  await registerPage.register(customer);
  await expect(page).toHaveURL(routes.login);
}

/** Logs in with the login form and lands on the account page. */
export async function logInThroughTheForm(page: Page, loginPage: LoginPage, customer: Registration): Promise<void> {
  await loginPage.open();
  await loginPage.login(customer.email, customer.password);
  await expect(page).toHaveURL(routes.account);
}
