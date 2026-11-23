# CHK-S06-payment-method-required

**the order cannot be placed before a payment method is chosen**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@checkout` `@negative` `@validation`
- **Story:** checkout
- **Acceptance criterion:** The order cannot be placed before a payment method is chosen
- **Test data:** —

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
| 4 | Look at the finish button without choosing a method | `finishButton` | Disabled |

## Expected outcome

- No order without a payment method

## Cleanup

- Creates an e2e customer through the API; no order
