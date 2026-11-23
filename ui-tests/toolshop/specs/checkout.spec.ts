import { test, expect, anonymous } from '../fixtures';
import { invalidLoginEmails, wrongPasswordFor } from '@test-support/toolshop/data/users';
import { products } from '@test-support/toolshop/data/catalog';
import { knownBugs } from '@test-support/toolshop/data/known-bugs';
import {
  buildAddress,
  paymentMethods,
  bankTransfers,
  buildCreditCard,
  invalidCreditCard,
  giftCards,
  instalments,
  buildGuest,
  paymentMethodList,
  postcodeOfWrongFormat,
} from '@test-support/toolshop/data/checkout';
import { cardExpiry } from '@test-support/toolshop/support/dates';
import { rules } from '@test-support/toolshop/data/rules';
import { messages } from '@test-support/toolshop/data/messages';

test.describe('Checkout', { tag: '@regression' }, () => {
  // These tests start in a clean browser, without the saved session.
  test.use(anonymous);

  test('a visitor must sign in or continue as guest before the address step', async ({ checkoutPage, seedCart }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.proceedToSignIn();
    await expect(checkoutPage.signInTab).toBeVisible();
    await expect(checkoutPage.guestTab).toBeVisible();
    await expect(checkoutPage.proceedFromSignInButton).toBeHidden();
  });

  test('the guest form shows a required error for every field', async ({ checkoutPage, seedCart }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.proceedToSignIn();
    await checkoutPage.guestTab.click();
    await checkoutPage.guestSubmitButton.click();
    await expect(checkoutPage.guestEmailError).toHaveText(messages.checkout.guestRequired.email);
    await expect(checkoutPage.guestFirstNameError).toHaveText(messages.checkout.guestRequired.firstName);
    await expect(checkoutPage.guestLastNameError).toHaveText(messages.checkout.guestRequired.lastName);
    await expect(checkoutPage.proceedAsGuestButton).toBeHidden();
  });

  test('a guest can place a cash-on-delivery order', { tag: '@smoke' }, async ({ checkoutPage, seedCart }) => {
    const guest = buildGuest();
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.proceedToSignIn();
    await checkoutPage.continueAsGuest(guest);
    await expect(checkoutPage.signInStep).toContainText(
      messages.checkout.guestProceed(guest.firstName, guest.lastName, guest.email),
    );
    await checkoutPage.proceedAsGuestButton.click();
    await checkoutPage.enterAddress(buildAddress());
    await checkoutPage.payWith(paymentMethods.cashOnDelivery);
    await expect(checkoutPage.orderConfirmation).toContainText(messages.checkout.orderThanks);
    await expect(checkoutPage.orderConfirmation).toContainText(rules.invoiceNumberPattern);
  });

  test('a signed-in customer is greeted by name and goes straight to the address', async ({
    checkoutPage,
    signedInCustomer,
    seedCart,
  }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.proceedToSignIn();
    await expect(checkoutPage.signInStep).toContainText(
      messages.checkout.signedIn(signedInCustomer.firstName, signedInCustomer.lastName),
    );
    await checkoutPage.proceedToAddress();
    await expect(checkoutPage.countrySelect).toBeVisible();
  });

  test('the address step cannot continue while a required field is empty', async ({
    checkoutPage,
    signedInCustomer,
    seedCart,
  }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToAddressAs(signedInCustomer);
    await checkoutPage.fillAddress(buildAddress());
    await expect(checkoutPage.proceedFromAddressButton).toBeEnabled();
    await checkoutPage.streetInput.fill('');
    await expect(checkoutPage.proceedFromAddressButton).toBeDisabled();
  });

  test('the order cannot be placed before a payment method is chosen', async ({
    checkoutPage,
    signedInCustomer,
    seedCart,
  }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await expect(checkoutPage.finishButton).toBeDisabled();
  });

  test('bank transfer with valid details places the order', async ({ checkoutPage, signedInCustomer, seedCart }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await checkoutPage.choosePayment(paymentMethods.bankTransfer);
    await checkoutPage.fillBankTransfer(bankTransfers.valid);
    await checkoutPage.placeOrder();
    await expect(checkoutPage.orderConfirmation).toContainText(rules.invoiceNumberPattern);
  });

  test('bank transfer details in the wrong format are refused field by field', async ({
    checkoutPage,
    signedInCustomer,
    seedCart,
  }) => {
    const errors = messages.checkout.paymentErrors;
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await checkoutPage.choosePayment(paymentMethods.bankTransfer);
    await checkoutPage.fillBankTransfer(bankTransfers.invalid);
    await expect(checkoutPage.paymentFieldErrors).toHaveText([
      errors.bankName,
      errors.accountName,
      errors.accountNumber,
    ]);
    await expect(checkoutPage.finishButton).toBeDisabled();
  });

  test('credit card with valid details places the order', async ({ checkoutPage, signedInCustomer, seedCart }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await checkoutPage.choosePayment(paymentMethods.creditCard);
    await checkoutPage.fillCreditCard(buildCreditCard());
    await checkoutPage.placeOrder();
    await expect(checkoutPage.orderConfirmation).toContainText(rules.invoiceNumberPattern);
  });

  test('credit card details in the wrong format are refused field by field', async ({
    checkoutPage,
    signedInCustomer,
    seedCart,
  }) => {
    const errors = messages.checkout.paymentErrors;
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await checkoutPage.choosePayment(paymentMethods.creditCard);
    await checkoutPage.fillCreditCard(buildCreditCard(invalidCreditCard));
    await expect(checkoutPage.paymentFieldErrors).toHaveText([errors.cardNumber, errors.expiryFormat, errors.cvv]);
    await expect(checkoutPage.finishButton).toBeDisabled();
  });

  test('a credit card that expired last month is refused', async ({ checkoutPage, signedInCustomer, seedCart }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await checkoutPage.choosePayment(paymentMethods.creditCard);
    await checkoutPage.fillCreditCard(buildCreditCard({ expiry: cardExpiry(-1) }));
    await expect(checkoutPage.paymentFieldErrors).toHaveText([messages.checkout.paymentErrors.expiryPast]);
    await expect(checkoutPage.finishButton).toBeDisabled();
  });

  test('a credit card that expires this month is accepted', async ({ checkoutPage, signedInCustomer, seedCart }) => {
    test.fail(true, knownBugs.cardExpiringThisMonthRefused);
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await checkoutPage.choosePayment(paymentMethods.creditCard);
    await checkoutPage.fillCreditCard(buildCreditCard({ expiry: cardExpiry(0) }));
    await checkoutPage.checkPayment();
    await expect(checkoutPage.paymentSuccessMessage).toHaveText(messages.checkout.paymentAccepted);
  });

  test('empty credit card fields are named in the error message', async ({
    checkoutPage,
    signedInCustomer,
    seedCart,
  }) => {
    test.fail(true, knownBugs.paymentErrorsUnreadable);
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await checkoutPage.choosePayment(paymentMethods.creditCard);
    await checkoutPage.checkPayment();
    await expect(checkoutPage.paymentErrorMessage).toContainText(messages.checkout.missingCardNumber);
  });

  test('gift card with valid details places the order', async ({ checkoutPage, signedInCustomer, seedCart }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await checkoutPage.choosePayment(paymentMethods.giftCard);
    await checkoutPage.fillGiftCard(giftCards.valid);
    await checkoutPage.placeOrder();
    await expect(checkoutPage.orderConfirmation).toContainText(rules.invoiceNumberPattern);
  });

  test('gift card details in the wrong format are refused field by field', async ({
    checkoutPage,
    signedInCustomer,
    seedCart,
  }) => {
    const errors = messages.checkout.paymentErrors;
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await checkoutPage.choosePayment(paymentMethods.giftCard);
    await checkoutPage.fillGiftCard(giftCards.invalid);
    await expect(checkoutPage.paymentFieldErrors).toHaveText([errors.giftCardNumber, errors.giftCardCode]);
    await expect(checkoutPage.finishButton).toBeDisabled();
  });

  test('buy now pay later cannot be confirmed without choosing the instalments', async ({
    checkoutPage,
    signedInCustomer,
    seedCart,
  }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await checkoutPage.choosePayment(paymentMethods.buyNowPayLater);
    await expect(checkoutPage.finishButton).toBeDisabled();
  });

  test('buy now pay later with instalments places the order', async ({ checkoutPage, signedInCustomer, seedCart }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await checkoutPage.choosePayment(paymentMethods.buyNowPayLater);
    await checkoutPage.chooseInstalments(instalments.three);
    await checkoutPage.placeOrder();
    await expect(checkoutPage.orderConfirmation).toContainText(rules.invoiceNumberPattern);
  });

  test('after an order the cart is empty', async ({ checkoutPage, signedInCustomer, seedCart }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await checkoutPage.payWith(paymentMethods.cashOnDelivery);
    await expect(checkoutPage.orderConfirmation).toContainText(rules.invoiceNumberPattern);
    // The site empties the cart in the background (DELETE /carts/<id>) after the confirmation; the counter going
    // away shows it is done. Opening another page before that cancels the request and the cart stays filled.
    await expect(checkoutPage.header.cartQuantity).toBeHidden();
    await checkoutPage.open();
    await expect(checkoutPage.header.cartQuantity).toBeHidden();
    await expect(checkoutPage.productTitles).toHaveCount(0);
    await expect(checkoutPage.proceedFromCartButton).toBeHidden();
  });

  test('a customer who signs in at the checkout is greeted and finds the account address filled in', async ({
    checkoutPage,
    newCustomer,
    seedCart,
  }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.proceedToSignIn();
    await checkoutPage.signInHere(newCustomer.email, newCustomer.password);
    await expect(checkoutPage.signInStep).toContainText(
      messages.checkout.signedIn(newCustomer.firstName, newCustomer.lastName),
    );
    await checkoutPage.proceedToAddress();
    // The address the account was registered with (through the API) is the one the customer sees.
    await expect(checkoutPage.countrySelect).toHaveValue(newCustomer.countryCode);
    await expect(checkoutPage.postalCodeInput).toHaveValue(newCustomer.postalCode);
    await expect(checkoutPage.houseNumberInput).toHaveValue(newCustomer.houseNumber);
    await expect(checkoutPage.streetInput).toHaveValue(newCustomer.street);
    await expect(checkoutPage.cityInput).toHaveValue(newCustomer.city);
    await expect(checkoutPage.stateInput).toHaveValue(newCustomer.state);
  });

  test('a wrong password at the checkout shows the invalid-credentials error', async ({
    checkoutPage,
    newCustomer,
    seedCart,
  }) => {
    // Our own e2e account, one wrong attempt: nothing is locked.
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.proceedToSignIn();
    await checkoutPage.signInHere(newCustomer.email, wrongPasswordFor(newCustomer.password));
    await expect(checkoutPage.signInError).toHaveText(messages.login.invalidCredentials);
    await expect(checkoutPage.proceedFromSignInButton).toBeHidden();
  });

  test('a guest email in the wrong format is refused', async ({ checkoutPage, seedCart }) => {
    const guest = buildGuest();
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.proceedToSignIn();
    await checkoutPage.continueAsGuest({ ...guest, email: invalidLoginEmails[0] });
    await expect(checkoutPage.guestEmailError).toHaveText(messages.checkout.guestEmailInvalid);
    await expect(checkoutPage.proceedAsGuestButton).toBeHidden();
  });

  test('the address step stays closed while any one address field is empty', async ({
    checkoutPage,
    signedInCustomer,
    seedCart,
  }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToAddressAs(signedInCustomer);
    await checkoutPage.fillAddress(buildAddress());
    await expect(checkoutPage.proceedFromAddressButton).toBeEnabled();
    for (const [name, field] of checkoutPage.typedAddressFields()) {
      const value = await field.inputValue();
      await field.fill('');
      await expect(checkoutPage.proceedFromAddressButton, `${name} empty`).toBeDisabled();
      await field.fill(value);
      await expect(checkoutPage.proceedFromAddressButton, `${name} filled again`).toBeEnabled();
    }
  });

  test('the postcode lookup at the checkout fills what the lookup API returns and explains a refused postcode', async ({
    checkoutPage,
    api,
    signedInCustomer,
    seedCart,
  }) => {
    const address = buildAddress();
    // Oracle: the shop's own lookup for the same postcode and house number.
    const expected = await api.postcodeLookup(address.countryCode, address.postalCode, address.houseNumber);
    expect(expected.street, 'the lookup knows this postcode').toBeTruthy();
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToAddressAs(signedInCustomer);
    await checkoutPage.fillAddress(address);
    await expect(checkoutPage.streetInput).toHaveValue(expected.street!);
    await expect(checkoutPage.cityInput).toHaveValue(expected.city!);
    await expect(checkoutPage.stateInput).toHaveValue(expected.state!);
    await checkoutPage.postalCodeInput.fill(postcodeOfWrongFormat);
    await expect(checkoutPage.postcodeLookupError).toContainText(messages.checkout.postcodeWrongFormat);
  });

  test('the payment list offers the five methods and buy now pay later offers 3, 6, 9 and 12 instalments', async ({
    checkoutPage,
    signedInCustomer,
    seedCart,
  }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await expect(checkoutPage.paymentMethodOptions).toHaveText(paymentMethodList);
    await checkoutPage.choosePayment(paymentMethods.buyNowPayLater);
    await expect(checkoutPage.instalmentOptions).toHaveText(Object.values(instalments));
  });

  test('a card payment cannot go on without the card holder name', async ({
    checkoutPage,
    signedInCustomer,
    seedCart,
  }) => {
    test.fail(true, knownBugs.cardHolderNotRequired);
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
    await checkoutPage.choosePayment(paymentMethods.creditCard);
    await checkoutPage.fillCreditCard(buildCreditCard());
    await expect(checkoutPage.finishButton).toBeEnabled();
    await checkoutPage.cardHolderInput.fill('');
    await checkoutPage.cardHolderInput.blur();
    await expect(checkoutPage.paymentFieldErrors).toHaveCount(1);
    await expect(checkoutPage.finishButton).toBeDisabled();
  });
});
