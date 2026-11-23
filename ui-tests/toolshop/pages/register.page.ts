import type { Locator } from '@playwright/test';
import { messages } from '@test-support/toolshop/data/messages';
import { BasePage } from '../../shared/base.page';
import { HeaderComponent } from '../components/header.component';
import type { Registration } from '@test-support/toolshop/data/registration';

/** Customer registration (/auth/register). A successful registration leads to the login page. */
export class RegisterPage extends BasePage {
  protected readonly path = '/auth/register';

  readonly header = new HeaderComponent(this.page);

  readonly firstName = this.page.getByTestId('first-name');
  readonly lastName = this.page.getByTestId('last-name');
  readonly dateOfBirth = this.page.getByTestId('dob');
  readonly country = this.page.getByTestId('country');
  readonly postalCode = this.page.getByTestId('postal_code');
  readonly houseNumber = this.page.getByTestId('house_number');
  readonly street = this.page.getByTestId('street');
  readonly city = this.page.getByTestId('city');
  readonly state = this.page.getByTestId('state');
  readonly phone = this.page.getByTestId('phone');
  readonly email = this.page.getByTestId('email');
  readonly password = this.page.getByTestId('password');
  readonly submitButton = this.page.getByTestId('register-submit');

  readonly firstNameError = this.page.getByTestId('first-name-error');
  readonly lastNameError = this.page.getByTestId('last-name-error');
  readonly dateOfBirthError = this.page.getByTestId('dob-error');
  readonly countryError = this.page.getByTestId('country-error');
  readonly postalCodeError = this.page.getByTestId('postal_code-error');
  readonly houseNumberError = this.page.getByTestId('house_number-error');
  readonly streetError = this.page.getByTestId('street-error');
  readonly cityError = this.page.getByTestId('city-error');
  readonly stateError = this.page.getByTestId('state-error');
  readonly phoneError = this.page.getByTestId('phone-error');
  readonly emailError = this.page.getByTestId('email-error');
  readonly passwordError = this.page.getByTestId('password-error');
  /** Errors the server returns after submitting (age, existing e-mail, leaked password, ...). */
  readonly serverError = this.page.getByTestId('register-error');
  readonly heading = this.page.locator('app-register').getByRole('heading');
  /** The address explanation above the postcode fields. */
  readonly addressHint = this.page.getByTestId('postcode-lookup-hint');
  /** The eye button next to the password; it has no test id or accessible name on the site. */
  readonly passwordVisibilityToggle = this.page.locator('app-register app-password-input').getByRole('button');
  /** Strength meter: the highlighted level ('active' class) and the bar's fill. No data-test attributes. */
  readonly activeStrengthLevel = this.page.locator('app-register .strength-labels .active');
  readonly strengthBarFill = this.page.locator('app-register .strength-bar .fill');
  // The password rules list under the field has no data-test attribute.
  readonly passwordHintRules = this.page.locator('app-register li');

  /**
   * Like a real user: country, postcode and house number first; the site then fills street, city and state
   * itself. Fields the lookup leaves empty are filled from the test data.
   */
  async fill(registration: Registration): Promise<void> {
    await this.firstName.fill(registration.firstName);
    await this.lastName.fill(registration.lastName);
    await this.dateOfBirth.fill(registration.dateOfBirth);
    const lookup = this.page
      .waitForResponse((r) => r.url().includes('/postcode-lookup') && r.url().includes('house_number='), {
        timeout: 5_000,
      })
      .catch(() => null);
    await this.country.selectOption({ label: registration.country });
    await this.postalCode.fill(registration.postalCode);
    await this.houseNumber.fill(registration.houseNumber);
    await lookup;
    await this.fillIfEmpty(this.street, registration.street);
    await this.fillIfEmpty(this.city, registration.city);
    await this.fillIfEmpty(this.state, registration.state);
    await this.phone.fill(registration.phone);
    await this.email.fill(registration.email);
    await this.password.fill(registration.password);
  }

  async submit(): Promise<void> {
    await this.submitButton.click();
  }

  async register(registration: Registration): Promise<void> {
    await this.fill(registration);
    await this.submit();
  }

  /** Types the country, postcode and house number only, and waits for the address lookup. */
  async lookUpAddress(registration: Registration): Promise<void> {
    const lookup = this.page.waitForResponse(
      (r) => r.url().includes('/postcode-lookup') && r.url().includes('house_number='),
    );
    await this.country.selectOption({ label: registration.country });
    await this.postalCode.fill(registration.postalCode);
    await this.houseNumber.fill(registration.houseNumber);
    await lookup;
  }

  /** Every field with its label text key (messages.registration.labels), for label checks. */
  fieldsByLabel(): [keyof typeof messages.registration.labels, Locator][] {
    return [
      ['firstName', this.firstName],
      ['lastName', this.lastName],
      ['dateOfBirth', this.dateOfBirth],
      ['country', this.country],
      ['postalCode', this.postalCode],
      ['houseNumber', this.houseNumber],
      ['street', this.street],
      ['city', this.city],
      ['state', this.state],
      ['phone', this.phone],
      ['email', this.email],
      ['password', this.password],
    ];
  }

  /** Types like a person, key by key: the strength meter listens to each keystroke. */
  async typePassword(password: string): Promise<void> {
    await this.password.clear();
    await this.password.pressSequentially(password);
  }

  private async fillIfEmpty(input: Locator, value: string): Promise<void> {
    if (!(await input.inputValue()).trim()) await input.fill(value);
  }
}
