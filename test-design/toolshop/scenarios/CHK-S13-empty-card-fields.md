# CHK-S13-empty-card-fields

**empty credit card fields are named in the error message**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@checkout` `@negative` `@validation` `@payment`
- **Story:** checkout
- **Acceptance criterion:** Empty credit card fields are named in the error message
- **Test data:** `card: all four fields left empty`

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
| 5 | Click 'Check payment' without filling the card | `checkPayment()` | An error that names the missing fields, e.g. '...credit card number field is required' |

## Expected outcome

- The customer learns what is missing

## Cleanup

- Creates an e2e customer through the API; no order

## Open questions

- KNOWN BUG (measured 2026-11-19): the card fields are not required in the form, so the button is enabled; the API answers 422 with { message, errors } but the page reads `error` and shows 'Unknown error'. The same happens for every API validation error of the payment step. The test is marked test.fail until fixed.
