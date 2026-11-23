import type { Locator, Request } from '@playwright/test';
import { rules } from '@test-support/toolshop/data/rules';
import { BasePage } from '../../shared/base.page';
import { HeaderComponent } from '../components/header.component';
import { ToastComponent } from '../components/toast.component';
import type { Address, BankTransfer, CreditCard, GiftCard } from '@test-support/toolshop/data/checkout';

/** Label the "finish" button gets once the payment is validated. */
const CONFIRM_LABEL = 'Confirm';

/**
 * The checkout wizard is a single page (/checkout) with four steps:
 *   1. Cart  ->  2. Sign in (or continue as guest; just continue when logged in)  ->  3. Address  ->  4. Payment
 */
export class CheckoutPage extends BasePage {
  protected readonly path = '/checkout';

  readonly header = new HeaderComponent(this.page);
  readonly toast = new ToastComponent(this.page);

  // 1. Cart
  readonly productTitles = this.page.getByTestId('product-title');
  readonly quantityInputs = this.page.getByTestId('product-quantity');
  readonly cartSubtotal = this.page.getByTestId('cart-subtotal');
  readonly cartDiscount = this.page.getByTestId('cart-discount');
  readonly cartEcoDiscount = this.page.getByTestId('cart-eco-discount');
  readonly cartTotal = this.page.getByTestId('cart-total');
  /** Step indicator above every step (no data-test attributes). */
  readonly stepLabels = this.page.locator('.steps-indicator li .label');
  readonly currentStepLabel = this.page.locator('.steps-indicator li.current .label');
  readonly cartColumnHeadings = this.page.locator('app-cart thead th');
  /** Labels of the summary rows ("Subtotal", "Discount (15%)", "Eco-Friendly Discount (5%)"). */
  readonly cartSummaryLabels = this.page.locator('app-cart tbody strong');
  /** Shown instead of the table when the cart is empty. */
  readonly emptyCartMessage = this.page.locator('app-cart p');
  readonly continueShoppingButton = this.page.getByTestId('continue-shopping');
  readonly proceedFromCartButton = this.page.getByTestId('proceed-1');
  // 2. Sign in / guest
  readonly signInStep = this.page.locator('app-login');
  readonly signInTab = this.page.getByRole('tab', { name: 'Sign in' });
  readonly guestTab = this.page.getByRole('tab', { name: 'Continue as Guest' });
  readonly guestEmailInput = this.page.getByTestId('guest-email');
  readonly guestFirstNameInput = this.page.getByTestId('guest-first-name');
  readonly guestLastNameInput = this.page.getByTestId('guest-last-name');
  readonly guestSubmitButton = this.page.getByTestId('guest-submit');
  readonly guestEmailError = this.page.getByTestId('guest-email-error');
  readonly guestFirstNameError = this.page.getByTestId('guest-first-name-error');
  readonly guestLastNameError = this.page.getByTestId('guest-last-name-error');
  readonly proceedFromSignInButton = this.page.getByTestId('proceed-2');
  /** The error of the sign-in tab's own login form ("Invalid email or password"). */
  readonly signInError = this.signInStep.getByTestId('login-error');
  readonly proceedAsGuestButton = this.page.getByTestId('proceed-2-guest');
  // 3. Address
  readonly countrySelect = this.page.getByTestId('country');
  readonly postalCodeInput = this.page.getByTestId('postal_code');
  readonly houseNumberInput = this.page.getByTestId('house_number');
  readonly streetInput = this.page.getByTestId('street');
  readonly cityInput = this.page.getByTestId('city');
  readonly stateInput = this.page.getByTestId('state');
  readonly proceedFromAddressButton = this.page.getByTestId('proceed-3');
  readonly postcodeLookupError = this.page.getByTestId('postcode-lookup-error');
  // 4. Payment
  readonly paymentMethodSelect = this.page.getByTestId('payment-method');
  readonly bankNameInput = this.page.getByTestId('bank_name');
  readonly accountNameInput = this.page.getByTestId('account_name');
  readonly accountNumberInput = this.page.getByTestId('account_number');
  readonly cardNumberInput = this.page.getByTestId('credit_card_number');
  readonly cardExpiryInput = this.page.getByTestId('expiration_date');
  readonly cardCvvInput = this.page.getByTestId('cvv');
  readonly cardHolderInput = this.page.getByTestId('card_holder_name');
  readonly giftCardNumberInput = this.page.getByTestId('gift_card_number');
  readonly giftCardCodeInput = this.page.getByTestId('validation_code');
  readonly instalmentsSelect = this.page.getByTestId('monthly_installments');
  /** The choices of the two lists, without their "Choose ..." placeholder. */
  readonly paymentMethodOptions = this.paymentMethodSelect.locator('option:not([value=""])');
  readonly instalmentOptions = this.instalmentsSelect.locator('option:not([value=""])');
  /** Format errors under the payment fields (they have no test id), in field order. */
  readonly paymentFieldErrors = this.page.locator('app-payment .alert-danger:not(:has([data-test]))');
  readonly paymentErrorMessage = this.page.getByTestId('payment-error-message');
  readonly paymentSuccessMessage = this.page.getByTestId('payment-success-message');
  readonly finishButton = this.page.getByTestId('finish');
  // Confirmation text: "Thanks for your order! Your invoice number is INV-...". The invoice number is checked
  // inside the text: the source's <span id="invoice-number"> loses its id in Angular's innerHTML sanitizer.
  readonly orderConfirmation = this.page.locator('#order-confirmation');

  // ---- 1. Cart ----------------------------------------------------------------------------------------------
  /** The cart line of a product. */
  cartLine(productName: string): Locator {
    return this.page.locator('tbody tr').filter({ has: this.page.getByTestId('product-title').getByText(productName) });
  }

  quantityOf(productName: string): Locator {
    return this.cartLine(productName).getByTestId('product-quantity');
  }

  /** The unit price column ("Price") of a product's line. */
  unitPriceOf(productName: string): Locator {
    return this.cartLine(productName).getByTestId('product-price');
  }

  /** The red remove button of a line; it has no data-test attribute and no accessible name on the site. */
  removeButtonOf(productName: string): Locator {
    return this.cartLine(productName).locator('.btn-danger');
  }

  linePriceOf(productName: string): Locator {
    return this.cartLine(productName).getByTestId('line-price');
  }

  /** The "for rent, price per hour" note under a rental's name. */
  rentalNoteOf(productName: string): Locator {
    return this.cartLine(productName).locator('small');
  }

  /** Types a quantity and leaves the field, like a user (the cart saves on change). */
  async setQuantity(productName: string, quantity: number): Promise<void> {
    const input = this.quantityOf(productName);
    await input.fill(String(quantity));
    await input.blur();
  }

  async remove(productName: string): Promise<void> {
    await this.removeButtonOf(productName).click();
  }

  async proceedToSignIn(): Promise<void> {
    await this.proceedFromCartButton.click();
  }

  // ---- 2. Sign in / guest -------------------------------------------------------------------------------------
  /**
   * When logged in, the sign-in step only needs "continue". If the address step then loads the customer's saved
   * address (GET /users/me; it does so right after a login at checkout), the site writes it into the form when it
   * arrives, and anything typed before that is overwritten (first e2e run: the house number was emptied and
   * "Proceed" never enabled). So: watch for that request while entering the step and wait for its answer.
   */
  async proceedToAddress(): Promise<void> {
    let savedAddress: Promise<unknown> | undefined;
    const watch = (request: Request) => {
      if (request.method() === 'GET' && request.url().includes('/users/me')) savedAddress = request.response();
    };
    this.page.on('request', watch);
    try {
      await this.proceedFromSignInButton.click();
      await this.countrySelect.waitFor();
    } finally {
      this.page.off('request', watch);
    }
    if (savedAddress) await savedAddress;
  }

  /** Signs in with the form of the sign-in step itself (a visitor who decides to log in at checkout). */
  async signInHere(email: string, password: string): Promise<void> {
    await this.signInTab.click();
    await this.signInStep.getByTestId('email').fill(email);
    await this.signInStep.getByTestId('password').fill(password);
    await this.signInStep.getByTestId('login-submit').click();
  }

  /** "Register your account" link of the sign-in step: a visitor who has no account yet. */
  async goToRegistration(): Promise<void> {
    await this.signInTab.click();
    await this.signInStep.getByTestId('register-link').click();
  }

  async continueAsGuest(guest: { email: string; firstName: string; lastName: string }): Promise<void> {
    await this.guestTab.click();
    await this.guestEmailInput.fill(guest.email);
    await this.guestFirstNameInput.fill(guest.firstName);
    await this.guestLastNameInput.fill(guest.lastName);
    await this.guestSubmitButton.click();
  }

  // ---- 3. Address ---------------------------------------------------------------------------------------------
  /**
   * Like a real user: enter country, postcode and house number; the site fills street/city/state from the
   * postcode itself. The server checks that the city matches the postcode; overwriting those fields gets the
   * order rejected with 422 (caught in the first runs, evidence: the TOOL-101 trace). If the lookup finds
   * nothing, the empty fields are filled from test data.
   */
  async fillAddress(address: Address): Promise<void> {
    const lookup = this.page
      .waitForResponse((r) => r.url().includes('/postcode-lookup') && r.url().includes('house_number='))
      .catch(() => null);
    await this.countrySelect.selectOption({ label: address.country });
    await this.postalCodeInput.fill(address.postalCode);
    await this.houseNumberInput.fill(address.houseNumber);
    await lookup;
    await this.fillIfEmpty(this.streetInput, address.street);
    await this.fillIfEmpty(this.cityInput, address.city);
    await this.fillIfEmpty(this.stateInput, address.state);
  }

  /** The address fields a customer types into, by name (the country is a list and cannot be emptied). */
  typedAddressFields(): [string, Locator][] {
    return [
      ['postal code', this.postalCodeInput],
      ['house number', this.houseNumberInput],
      ['street', this.streetInput],
      ['city', this.cityInput],
      ['state', this.stateInput],
    ];
  }

  async enterAddress(address: Address): Promise<void> {
    await this.fillAddress(address);
    await this.proceedFromAddressButton.click();
  }

  private async fillIfEmpty(input: Locator, value: string): Promise<void> {
    if (!(await input.inputValue()).trim()) await input.fill(value);
  }

  // ---- 4. Payment ---------------------------------------------------------------------------------------------
  async choosePayment(method: string): Promise<void> {
    await this.paymentMethodSelect.selectOption({ label: method });
  }

  async fillBankTransfer(details: BankTransfer): Promise<void> {
    await this.bankNameInput.fill(details.bankName);
    await this.accountNameInput.fill(details.accountName);
    await this.accountNumberInput.fill(details.accountNumber);
  }

  /** Only the given fields are typed, so a test can leave some empty or break one format. */
  async fillCreditCard(card: Partial<CreditCard>): Promise<void> {
    if (card.number !== undefined) await this.cardNumberInput.fill(card.number);
    if (card.expiry !== undefined) await this.cardExpiryInput.fill(card.expiry);
    if (card.cvv !== undefined) await this.cardCvvInput.fill(card.cvv);
    if (card.holder !== undefined) await this.cardHolderInput.fill(card.holder);
  }

  async fillGiftCard(card: GiftCard): Promise<void> {
    await this.giftCardNumberInput.fill(card.number);
    await this.giftCardCodeInput.fill(card.validationCode);
  }

  async chooseInstalments(option: string): Promise<void> {
    await this.instalmentsSelect.selectOption({ label: option });
  }

  /** First click of the finish button: the site validates the payment ("Check payment"). */
  async checkPayment(): Promise<void> {
    await this.finishButton.click();
  }

  /**
   * Payment takes two steps: "Check payment" validates the payment, then the same button becomes "Confirm"
   * and places the order. The second click waits until the label is "Confirm": the success message can appear
   * before the label changes, and a click in between does not place the order (caught in the first run,
   * evidence: TOOL-101).
   */
  async placeOrder(): Promise<void> {
    await this.checkPayment();
    await this.paymentSuccessMessage.waitFor();
    const order = this.page.waitForResponse(
      (r) => r.request().method() === 'POST' && /\/invoices(\/guest)?$/.test(new URL(r.url()).pathname),
    );
    await this.finishButton.filter({ hasText: CONFIRM_LABEL }).click();
    // A failed order leaves the page silently on "Confirm"; say what the server answered instead of timing out
    // later on a missing confirmation.
    const response = await order;
    if (!response.ok()) {
      const path = new URL(response.url()).pathname;
      throw new Error(
        `Placing the order failed: POST ${path} answered HTTP ${response.status()}: ${await response.text()}`,
      );
    }
  }

  /**
   * The invoice number from the order confirmation ("... Your invoice number is INV-2026000091."). Read from the
   * text: the site renders it as HTML, and Angular strips the id of the span around the number.
   */
  async confirmedInvoiceNumber(): Promise<string> {
    await this.orderConfirmation.filter({ hasText: rules.invoiceNumberPattern }).waitFor();
    const match = (await this.orderConfirmation.innerText()).match(rules.invoiceNumberPattern);
    if (!match) throw new Error('The order confirmation shows no invoice number');
    return match[0];
  }

  /** Payment methods without details (cash on delivery). */
  async payWith(method: string): Promise<void> {
    await this.choosePayment(method);
    await this.placeOrder();
  }

  /**
   * Cart -> sign-in step -> address step, for a customer who is already logged in. Waits until the sign-in step
   * greets exactly this customer, so an order can never go to another (e.g. a shared demo) account.
   */
  async goToAddressAs(customer: { firstName: string; lastName: string }): Promise<void> {
    await this.proceedToSignIn();
    await this.signInStep.getByText(`${customer.firstName} ${customer.lastName}`).waitFor();
    await this.proceedToAddress();
  }

  /** As goToAddressAs, then enters the address: ready to pay. */
  async goToPaymentAs(customer: { firstName: string; lastName: string }, address: Address): Promise<void> {
    await this.goToAddressAs(customer);
    await this.enterAddress(address);
  }
}
