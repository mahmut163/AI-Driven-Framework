/**
 * Confirmed product bugs that a test documents with `test.fail(true, knownBugs.x)`.
 *
 * The test keeps the REQUIRED behaviour as its assertion. While the bug exists the test "passes as an expected
 * failure", so the suite stays green and the bug stays visible in the report. When the bug is fixed the test
 * fails ("expected to fail but passed"): that is the signal to remove the test.fail line and close the bug.
 * Each entry names the scenario that holds the evidence.
 *
 * Both age bugs have one root cause in the API (StoreCustomer.php): the limits are built from one mutable date,
 * $dt->subYears(18) then $dt->subYears(75), so the upper limit becomes 93 years; and 'before:' is strict, so the
 * 18th birthday itself is refused.
 */
export const knownBugs = {
  /**
   * CAT-S28: the two price range handles are announced as "ngx-slider" and "ngx-slider-max" (the component's internal
   * names), not as minimum and maximum price (checked on 2026-11-23).
   */
  priceHandlesUnnamed: 'Known bug (CAT-S28): the price range handles have no meaningful name for screen readers',
  /**
   * CHK-S25: with the card holder name emptied, no error appears and "Check payment" stays enabled (first run,
   * 2026-11-20, page snapshot): the form does not require the holder although its template has a required message.
   */
  cardHolderNotRequired: 'Known bug (CHK-S25): the card holder name is not required on the payment form',
  /**
   * CART-S18: the remove button is an <a> without href, text or aria-label: it cannot take keyboard focus and has no
   * accessible name, so keyboard and screen-reader users cannot remove a product (checked on 2026-11-20).
   */
  cartRemoveButtonNotAccessible:
    'Known bug (CART-S18): the cart remove button cannot be reached by keyboard and has no name',
  /** REG-S09: the rule and the hint say 8 characters; a 7-character password gets "minimal 6 characters long". */
  passwordTooShortMessageWrong: 'Known bug (REG-S09): the too-short password message says 6 characters, the rule is 8',
  /**
   * REG-S19: the strength bar stays at 0% and no level is highlighted, whatever is typed (checked by real typing on
   * 2026-11-20 with a 15-character password using every character class).
   */
  passwordStrengthMeterStuck: 'Known bug (REG-S19): the password strength meter never moves',
  /** REG-S05: dates of birth 75-92 years ago are accepted; only 93+ is rejected, with a "younger than 75" message. */
  maximumAgeNotEnforced: 'Known bug (REG-S05): customers aged 75-92 can register; the server only rejects 93+',
  /** REG-S15: on the 18th birthday the server still answers "Customer must be 18 years old." */
  eighteenthBirthdayRejected: 'Known bug (REG-S15): a customer who turns 18 today is rejected',
  /** CHK-S12: the form accepts this month's expiry; the API ("date after today") refuses it, the page says "Unknown error". */
  cardExpiringThisMonthRefused: 'Known bug (CHK-S12): a card that expires this month is refused with "Unknown error"',
  /**
   * CHK-S13: the API's validation errors come as { message, errors }; the page reads `error` and shows "Unknown
   * error", so the customer never learns which payment field is missing.
   */
  /**
   * CART-S15: without a cart in the browser (new visitor, or right after an order) the cart step stays blank and the
   * page throws "TypeError: Cannot read properties of null (reading 'cart_items')" over and over.
   */
  cartPageBlankWithoutCart: 'Known bug (CART-S15): the cart page is blank instead of saying the cart is empty',
  /**
   * API-S (payment): POST /payment/check answers 200 "Payment was successful" for any payment_method it does not
   * know; only the five methods of the shop should pass (POST /invoices does check the list).
   */
  unknownPaymentMethodAccepted: 'Known bug (API payment check): an unknown payment method is accepted with 200',
  /**
   * INV-S08: a card payment is stored with the full card number, expiry and CVV (PaymentCreditCardDetails has no
   * hidden fields) and the invoice page lists every stored detail, so the customer's invoice shows them in clear.
   */
  cardDetailsShownOnInvoice: 'Known bug (INV-S08): the invoice shows the full card number and the CVV',
  /**
   * INV-S14: the invoice PDF is queued (status INITIATED within a minute of the order) but never made: it stayed
   * INITIATED for over 3 minutes in every run on 2026-11-19 and 2026-11-20, so "Download PDF" never enables.
   * The shop's background worker does not process the queue.
   */
  invoicePdfNeverGenerated: 'Known bug (INV-S14): the invoice PDF is queued but never generated',
  paymentErrorsUnreadable: 'Known bug (CHK-S13): payment validation errors are shown as "Unknown error"',
};
