# CHK-S09-credit-card

**credit card with valid details places the order**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@checkout` `@payment`
- **Story:** checkout
- **Acceptance criterion:** Credit card with valid details places the order
- **Test data:** `card: buildCreditCard() (4111-1111-1111-1111, next month, CVV 123, Jane Tester)`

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
| 5 | Fill number, expiry, CVV, holder | `fillCreditCard(buildCreditCard())` | No field errors |
| 6 | 'Check payment', then 'Confirm' | `placeOrder()` | 'Payment was successful', then the invoice number |

## Expected outcome

- Card orders go through

## Cleanup

- Places a real order on the test's own e2e account (the site has no order deletion)

## Open questions

- Any number in the 0000-0000-0000-0000 format is accepted: no Luhn check. Fine for a demo; a real shop needs a payment provider check.
