import { test, expect, anonymous } from '../fixtures';
import {
  users,
  unknownUser,
  invalidLoginEmails,
  sqlInjectionPassword,
  brokenSessionToken,
  wrongPasswordFor,
} from '@test-support/toolshop/data/users';
import { swapCase, textOfLength } from '@test-support/toolshop/support/text';
import { plantSessionToken } from '../support/session';
import { routes } from '@test-support/toolshop/data/navigation';
import { rules } from '@test-support/toolshop/data/rules';
import { messages } from '@test-support/toolshop/data/messages';

test.describe('Login', { tag: '@regression' }, () => {
  // These tests start in a clean browser, without the saved session.
  test.use(anonymous);

  test(
    'valid customer logs in and sees their name on the account page',
    { tag: '@smoke' },
    async ({ page, loginPage }) => {
      const user = await loginPage.loginWithAvailableAccount(users.customers);
      await expect(page).toHaveURL(/\/account/);
      await expect(loginPage.header.userMenu).toContainText(user.name);
    },
  );

  test('an unregistered email gets the invalid-credentials error', async ({ page, loginPage }) => {
    await loginPage.open();
    await loginPage.attemptLogin(unknownUser.email, unknownUser.password);
    await expect(loginPage.loginError).toHaveText(messages.login.invalidCredentials);
    await expect(page).toHaveURL(routes.login);
  });

  test('a wrong password for an existing account gets the same invalid-credentials error', async ({
    page,
    loginPage,
    newCustomer,
  }) => {
    await loginPage.open();
    await loginPage.attemptLogin(newCustomer.email, wrongPasswordFor(newCustomer.password));
    await expect(loginPage.loginError).toHaveText(messages.login.invalidCredentials);
    await expect(page).toHaveURL(routes.login);
  });

  test('the password is case sensitive', async ({ page, loginPage, newCustomer }) => {
    await loginPage.open();
    await loginPage.attemptLogin(newCustomer.email, swapCase(newCustomer.password));
    await expect(loginPage.loginError).toHaveText(messages.login.invalidCredentials);
    await expect(page).toHaveURL(routes.login);
  });

  test('an SQL injection in the password is refused like a wrong password', async ({ page, loginPage }) => {
    await loginPage.open();
    await loginPage.attemptLogin(unknownUser.email, sqlInjectionPassword);
    await expect(loginPage.loginError).toHaveText(messages.login.invalidCredentials);
    await expect(page).toHaveURL(routes.login);
  });

  test('email and password required errors when the fields are empty', async ({ page, loginPage }) => {
    await loginPage.open();
    await loginPage.login('', '');
    await expect(loginPage.emailError).toHaveText(messages.login.emailRequired);
    await expect(loginPage.passwordError).toHaveText(messages.login.passwordRequired);
    await expect(page).toHaveURL(routes.login);
  });

  test('an empty email alone shows only the email required error', async ({ loginPage }) => {
    await loginPage.open();
    await loginPage.login('', unknownUser.password);
    await expect(loginPage.emailError).toHaveText(messages.login.emailRequired);
    await expect(loginPage.passwordError).toBeHidden();
  });

  test('an empty password alone shows only the password required error', async ({ loginPage }) => {
    await loginPage.open();
    await loginPage.login(unknownUser.email, '');
    await expect(loginPage.passwordError).toHaveText(messages.login.passwordRequired);
    await expect(loginPage.emailError).toBeHidden();
  });

  test('badly formatted email addresses are rejected with a format error', async ({ loginPage }) => {
    await loginPage.open();
    for (const email of invalidLoginEmails) {
      await loginPage.login(email, unknownUser.password);
      await expect(loginPage.emailError, email).toHaveText(messages.login.emailInvalid);
    }
    await expect(loginPage.loginError).toBeHidden();
  });

  test('a password shorter or longer than allowed gets a length error', async ({ loginPage }) => {
    await loginPage.open();
    for (const length of [rules.loginPasswordMinLength - 1, rules.loginPasswordMaxLength + 1]) {
      await loginPage.login(unknownUser.email, textOfLength(length, 'e2e'));
      await expect(loginPage.passwordError, `${length} characters`).toHaveText(messages.login.passwordLength);
    }
    await expect(loginPage.loginError).toBeHidden();
  });

  test('passwords of exactly the minimum and maximum length reach the server', async ({ loginPage }) => {
    await loginPage.open();
    for (const length of [rules.loginPasswordMinLength, rules.loginPasswordMaxLength]) {
      await loginPage.attemptLogin(unknownUser.email, textOfLength(length, 'e2e'));
      await expect(loginPage.passwordError, `${length} characters`).toBeHidden();
      await expect(loginPage.loginError, `${length} characters`).toHaveText(messages.login.invalidCredentials);
    }
  });

  test('spaces around the email address are ignored', async ({ page, loginPage, newCustomer }) => {
    await loginPage.open();
    await loginPage.login(`  ${newCustomer.email}  `, newCustomer.password);
    await expect(page).toHaveURL(routes.account);
    await expect(loginPage.header.userMenu).toContainText(`${newCustomer.firstName} ${newCustomer.lastName}`);
  });

  test('three wrong passwords lock the account even for the right password', async ({
    page,
    loginPage,
    newCustomer,
  }) => {
    await loginPage.open();
    for (let attempt = 1; attempt <= rules.maxFailedLogins; attempt++) {
      await loginPage.attemptLogin(newCustomer.email, wrongPasswordFor(newCustomer.password));
      await expect(loginPage.loginError, `attempt ${attempt}`).toHaveText(messages.login.invalidCredentials);
    }
    await loginPage.attemptLogin(newCustomer.email, newCustomer.password);
    await expect(loginPage.loginError).toHaveText(messages.login.accountLocked);
    await expect(page).toHaveURL(routes.login);
  });

  test('two wrong passwords do not lock the account', async ({ page, loginPage, newCustomer }) => {
    await loginPage.open();
    for (let attempt = 1; attempt < rules.maxFailedLogins; attempt++) {
      await loginPage.attemptLogin(newCustomer.email, wrongPasswordFor(newCustomer.password));
    }
    await loginPage.login(newCustomer.email, newCustomer.password);
    await expect(page).toHaveURL(routes.account);
  });

  test('the eye button shows and hides the password', async ({ loginPage }) => {
    await loginPage.open();
    await loginPage.passwordInput.fill(unknownUser.password);
    await expect(loginPage.passwordInput).toHaveAttribute('type', 'password');
    await loginPage.passwordVisibilityToggle.click();
    await expect(loginPage.passwordInput).toHaveAttribute('type', 'text');
    await expect(loginPage.passwordInput).toHaveValue(unknownUser.password);
    await loginPage.passwordVisibilityToggle.click();
    await expect(loginPage.passwordInput).toHaveAttribute('type', 'password');
  });

  test('the login form links to registration and password recovery', async ({ page, loginPage }) => {
    await loginPage.open();
    await loginPage.registerLink.click();
    await expect(page).toHaveURL(routes.register);
    await loginPage.open();
    await loginPage.forgotPasswordLink.click();
    await expect(page).toHaveURL(routes.forgotPassword);
  });

  test('account pages send a visitor who is not logged in to the login page', async ({ page, accountPage }) => {
    await accountPage.open();
    await expect(page).toHaveURL(routes.login);
    await accountPage.openFavorites();
    await expect(page).toHaveURL(routes.login);
  });

  test('a broken session token does not open the account page', async ({ page, productListPage, accountPage }) => {
    await productListPage.open();
    await plantSessionToken(page, brokenSessionToken);
    await accountPage.open();
    await expect(page).not.toHaveURL(routes.account);
    await expect(accountPage.header.signInLink).toBeVisible();
  });

  test('the session survives a page reload', async ({ page, loginPage }) => {
    await loginPage.loginWithAvailableAccount(users.customers);
    await expect(page).toHaveURL(routes.account);
    await page.reload();
    await expect(page).toHaveURL(routes.account);
    await expect(loginPage.header.userMenu).toBeVisible();
    await expect(loginPage.header.signInLink).toBeHidden();
  });

  test('signing out ends the session and the account pages ask for login again', async ({
    page,
    loginPage,
    accountPage,
  }) => {
    await loginPage.loginWithAvailableAccount(users.customers);
    await loginPage.header.signOut();
    await expect(loginPage.header.signInLink).toBeVisible();
    await accountPage.open();
    await expect(page).toHaveURL(routes.login);
  });

  test('the login page shows its heading, field labels, button text and Google sign-in', async ({
    page,
    loginPage,
  }) => {
    await loginPage.open();
    await expect(loginPage.heading).toHaveText(messages.login.pageTitle);
    // The accessible name comes from the field's own label: proves the label belongs to the field.
    await expect(loginPage.emailInput).toHaveAccessibleName(new RegExp(`^${messages.login.emailLabel}`));
    await expect(loginPage.passwordInput).toHaveAccessibleName(new RegExp(`^${messages.login.passwordLabel}`));
    await expect(loginPage.loginButton).toHaveValue(messages.login.loginButton);
    await expect(page.getByRole('button', { name: messages.login.googleButton })).toBeVisible();
  });

  test('the email address is not case sensitive', async ({ page, loginPage, newCustomer }) => {
    await loginPage.open();
    await loginPage.login(newCustomer.email.toUpperCase(), newCustomer.password);
    await expect(page).toHaveURL(routes.account);
    await expect(loginPage.header.userMenu).toContainText(`${newCustomer.firstName} ${newCustomer.lastName}`);
  });

  test('the login error is announced to screen readers', async ({ loginPage }) => {
    await loginPage.open();
    await loginPage.attemptLogin(unknownUser.email, unknownUser.password);
    await expect(loginPage.loginError).toHaveText(messages.login.invalidCredentials);
    // "assertive": a screen reader reads the error at once, without the user searching the page for it.
    await expect(loginPage.loginError).toHaveAttribute('aria-live', 'assertive');
  });
});
