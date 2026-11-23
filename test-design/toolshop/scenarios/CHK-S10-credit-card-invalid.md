# CHK-S10-credit-card-invalid

**credit card details in the wrong format are refused field by field**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@checkout` `@negative` `@validation` `@payment`
- **Story:** checkout
- **Acceptance criterion:** Credit card details in the wrong format are refused field by field
- **Test data:** `card: invalidCreditCard: 4111111111111111 (no hyphens), 13/2030, CVV 12`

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
| 5 | Fill the invalid number, expiry and CVV | `fillCreditCard(buildCreditCard(invalidCreditCard))` | 'Invalid card number format.', 'Invalid date format. Use MM/YYYY.', 'CVV must be 3 or 4 digits.' |
| 6 | Look at the finish button | `finishButton` | Disabled |

## Expected outcome

- Each wrong field is named

## Cleanup

- Creates an e2e customer through the API; no order

## Open questions

- The card number must be typed WITH hyphens; a number without hyphens (as printed on most cards) is refused.
- A holder name with digits disables the button without any message (the message exists only for 'required', which is never set).
