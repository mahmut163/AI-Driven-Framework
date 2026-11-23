import { test, expect, anonymous } from '../fixtures';
import { routes } from '@test-support/toolshop/data/navigation';
import {
  buildRegistration,
  buildPassword,
  weakPasswords,
  leakedPassword,
  existingCustomerEmail,
  invalidRegistrationValues,
} from '@test-support/toolshop/data/registration';
import { isoDateYearsAgo } from '@test-support/toolshop/support/dates';
import { knownBugs } from '@test-support/toolshop/data/known-bugs';
import { textOfLength } from '@test-support/toolshop/support/text';
import { rules } from '@test-support/toolshop/data/rules';
import { messages } from '@test-support/toolshop/data/messages';

test.describe('Registration', { tag: '@regression' }, () => {
  // These tests start in a clean browser, without the saved session.
  test.use(anonymous);

  test(
    'a new customer registers and logs in with the new account',
    { tag: '@smoke' },
    async ({ page, loginPage, registerPage }) => {
      const registration = buildRegistration();
      await registerPage.open();
      await registerPage.register(registration);
      await expect(page).toHaveURL(routes.login);
      await loginPage.login(registration.email, registration.password);
      await expect(page).toHaveURL(routes.account);
      await expect(loginPage.header.userMenu).toContainText(`${registration.firstName} ${registration.lastName}`);
    },
  );

  test('the empty registration form shows a required error for every field', async ({ page, registerPage }) => {
    const required = messages.registration.required;
    await registerPage.open();
    await registerPage.submit();
    await expect(registerPage.firstNameError).toContainText(required.firstName);
    await expect(registerPage.lastNameError).toContainText(required.lastName);
    await expect(registerPage.dateOfBirthError).toContainText(required.dateOfBirth);
    await expect(registerPage.countryError).toContainText(required.country);
    await expect(registerPage.postalCodeError).toContainText(required.postalCode);
    await expect(registerPage.houseNumberError).toContainText(required.houseNumber);
    await expect(registerPage.streetError).toContainText(required.street);
    await expect(registerPage.cityError).toContainText(required.city);
    await expect(registerPage.stateError).toContainText(required.state);
    await expect(registerPage.phoneError).toContainText(required.phone);
    await expect(registerPage.emailError).toContainText(required.email);
    await expect(registerPage.passwordError).toContainText(required.password);
    await expect(page).toHaveURL(routes.register);
  });

  test('a date of birth in the wrong format is rejected', async ({ page, registerPage }) => {
    await registerPage.open();
    await registerPage.register(buildRegistration({ dateOfBirth: invalidRegistrationValues.dateOfBirth }));
    await expect(registerPage.dateOfBirthError).toHaveText(messages.registration.dateOfBirthFormat);
    await expect(page).toHaveURL(routes.register);
  });

  test('a customer one day younger than 18 cannot register', async ({ page, registerPage }) => {
    await registerPage.open();
    await registerPage.register(buildRegistration({ dateOfBirth: isoDateYearsAgo(rules.minCustomerAge, -1) }));
    await expect(registerPage.serverError).toContainText(messages.registration.tooYoung);
    await expect(page).toHaveURL(routes.register);
  });

  test('a customer who turns 18 today can register', async ({ page, registerPage }) => {
    test.fail(true, knownBugs.eighteenthBirthdayRejected);
    await registerPage.open();
    await registerPage.register(buildRegistration({ dateOfBirth: isoDateYearsAgo(rules.minCustomerAge) }));
    await expect(page).toHaveURL(routes.login);
  });

  test('a customer aged 75 or older cannot register', async ({ page, registerPage }) => {
    test.fail(true, knownBugs.maximumAgeNotEnforced);
    await registerPage.open();
    await registerPage.register(buildRegistration({ dateOfBirth: isoDateYearsAgo(rules.maxCustomerAge, 1) }));
    await expect(registerPage.serverError).toContainText(messages.registration.tooOld);
    await expect(page).toHaveURL(routes.register);
  });

  test('an invalid email address is rejected at registration', async ({ page, registerPage }) => {
    await registerPage.open();
    await registerPage.register(buildRegistration({ email: invalidRegistrationValues.email }));
    await expect(registerPage.emailError).toHaveText(messages.registration.emailInvalid);
    await expect(page).toHaveURL(routes.register);
  });

  test('an email address that is already registered is rejected', async ({ page, registerPage }) => {
    await registerPage.open();
    await registerPage.register(buildRegistration({ email: existingCustomerEmail }));
    await expect(registerPage.serverError).toContainText(messages.registration.emailTaken);
    await expect(page).toHaveURL(routes.register);
  });

  test('a phone number with letters is rejected', async ({ page, registerPage }) => {
    await registerPage.open();
    await registerPage.register(buildRegistration({ phone: invalidRegistrationValues.phone }));
    await expect(registerPage.phoneError).toHaveText(messages.registration.phoneDigitsOnly);
    await expect(page).toHaveURL(routes.register);
  });

  test('a password one character shorter than the minimum is rejected', async ({ page, registerPage }) => {
    test.fail(true, knownBugs.passwordTooShortMessageWrong);
    await registerPage.open();
    await registerPage.register(buildRegistration({ password: buildPassword(rules.passwordMinLength - 1) }));
    // The message must name the real minimum; the site says 6 today.
    await expect(registerPage.passwordError).toHaveText(
      messages.registration.passwordTooShort(rules.passwordMinLength),
    );
    await expect(page).toHaveURL(routes.register);
  });

  test('a password missing an uppercase letter, a digit or a symbol is rejected', async ({ page, registerPage }) => {
    await registerPage.open();
    await registerPage.fill(buildRegistration());
    for (const password of Object.values(weakPasswords)) {
      await registerPage.password.fill(password);
      await registerPage.submit();
      await expect(registerPage.passwordError).toHaveText(messages.registration.passwordInvalidCharacters);
    }
    await expect(page).toHaveURL(routes.register);
  });

  test('a password that appeared in a data leak is rejected', async ({ page, registerPage }) => {
    await registerPage.open();
    await registerPage.register(buildRegistration({ password: leakedPassword }));
    await expect(registerPage.serverError).toContainText(messages.registration.passwordLeaked);
    await expect(page).toHaveURL(routes.register);
  });

  test('first and last names longer than allowed are rejected', async ({ page, registerPage }) => {
    await registerPage.open();
    await registerPage.register(
      buildRegistration({
        firstName: textOfLength(rules.firstNameMaxLength + 1),
        lastName: textOfLength(rules.lastNameMaxLength + 1),
      }),
    );
    await expect(registerPage.serverError).toContainText(messages.registration.firstNameTooLong);
    await expect(registerPage.serverError).toContainText(messages.registration.lastNameTooLong);
    await expect(page).toHaveURL(routes.register);
  });

  test('the postcode lookup fills street, city and state', async ({ registerPage }) => {
    await registerPage.open();
    await registerPage.lookUpAddress(buildRegistration());
    await expect(registerPage.street).not.toHaveValue('');
    await expect(registerPage.city).not.toHaveValue('');
    await expect(registerPage.state).not.toHaveValue('');
  });

  test('the password field explains the four password rules', async ({ registerPage }) => {
    await registerPage.open();
    await expect(registerPage.passwordHintRules).toHaveText(messages.registration.passwordHint);
  });

  test('the registration page shows its heading, a label for every field and the address hint', async ({
    registerPage,
  }) => {
    await registerPage.open();
    await expect(registerPage.heading).toHaveText(messages.registration.pageTitle);
    // The accessible name comes from the field's own label: proves each label belongs to its field.
    for (const [key, field] of registerPage.fieldsByLabel()) {
      await expect(field, key).toHaveAccessibleName(new RegExp(`^${messages.registration.labels[key]}`));
    }
    await expect(registerPage.addressHint).toHaveText(messages.registration.addressHint);
  });

  test('an already registered email typed in capitals is rejected', async ({ page, registerPage, newCustomer }) => {
    // newCustomer is our own e2e account: a demo account's address is never re-registered in another case.
    await registerPage.open();
    await registerPage.register(buildRegistration({ email: newCustomer.email.toUpperCase() }));
    await expect(registerPage.serverError).toContainText(messages.registration.emailTaken);
    await expect(page).toHaveURL(routes.register);
  });

  test('the eye button shows and hides the registration password', async ({ registerPage }) => {
    const password = buildPassword();
    await registerPage.open();
    await registerPage.password.fill(password);
    await expect(registerPage.password).toHaveAttribute('type', 'password');
    await registerPage.passwordVisibilityToggle.click();
    await expect(registerPage.password).toHaveAttribute('type', 'text');
    await expect(registerPage.password).toHaveValue(password);
    await registerPage.passwordVisibilityToggle.click();
    await expect(registerPage.password).toHaveAttribute('type', 'password');
  });

  test('the password strength meter rises from weak to a strong level', async ({ registerPage }) => {
    test.fail(true, knownBugs.passwordStrengthMeterStuck);
    const [weakest, ...stronger] = messages.registration.strengthLevels;
    await registerPage.open();
    await registerPage.typePassword(weakPasswords.noUppercase.slice(0, 3));
    await expect(registerPage.activeStrengthLevel).toHaveText(weakest);
    await expect(registerPage.strengthBarFill).not.toHaveAttribute('style', /width: 0%/);
    // Every rule met and well over the minimum length: one of the strong levels.
    await registerPage.typePassword(buildPassword(rules.passwordMinLength * 2));
    await expect(registerPage.activeStrengthLevel).toHaveText(new RegExp(`^(${stronger.slice(1).join('|')})$`));
  });

  test('the postcode lookup fills the street, city and state that the lookup API returns', async ({
    registerPage,
    api,
  }) => {
    const registration = buildRegistration();
    // Oracle: the shop's own lookup for the same postcode and house number (no fixed address in the test).
    const expected = await api.postcodeLookup(
      registration.countryCode,
      registration.postalCode,
      registration.houseNumber,
    );
    expect(expected.street, 'the lookup knows this postcode').toBeTruthy();
    await registerPage.open();
    await registerPage.lookUpAddress(registration);
    await expect(registerPage.street).toHaveValue(expected.street!);
    await expect(registerPage.city).toHaveValue(expected.city!);
    await expect(registerPage.state).toHaveValue(expected.state!);
  });
});
