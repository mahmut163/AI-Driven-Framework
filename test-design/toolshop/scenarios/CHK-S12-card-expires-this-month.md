# CHK-S12-card-expires-this-month

**a credit card that expires this month is accepted**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@checkout` `@boundary` `@payment`
- **Story:** checkout
- **Acceptance criterion:** A credit card that expires this month is accepted
- **Test data:** `expiry: cardExpiry(0) (this month)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- Set-up through the API (not the subject of the test): a new e2e customer is registered and logged in (signedInCustomer); orders go to this account, never to a shared demo account

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Claw Hammer x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Go through 'Proceed to checkout', the sign-in step (it greets the e2e customer by name) and a valid Austrian address | `checkoutPage.goToPaymentAs(signedInCustomer, buildAddress())` | Step 4 'Payment' is shown |
| 4 | Choose creditCard | `checkoutPage.choosePayment(paymentMethods.creditCard)` | The method's fields appear |
| 5 | Fill a valid card that expires this month | `fillCreditCard(buildCreditCard({ expiry: cardExpiry(0) }))` | No field error |
| 6 | Click 'Check payment' | `checkPayment()` | 'Payment was successful' |

## Expected outcome

- A card is valid until the end of its expiry month

## Cleanup

- Creates an e2e customer through the API; no order

## Open questions

- KNOWN BUG (measured 2026-11-19 against POST /payment/check): the form accepts this month, the API refuses it ('The payment details.expiration date field must be a date after today.') and the page shows only 'Unknown error'. Cause: the API rule is 'date_format:m/Y|after:today'; an m/Y date is read as today's day of that month, which is not after today. The test keeps the required behaviour and is marked test.fail until fixed.
