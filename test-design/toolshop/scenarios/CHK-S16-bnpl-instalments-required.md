# CHK-S16-bnpl-instalments-required

**buy now pay later cannot be confirmed without choosing the instalments**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@checkout` `@negative` `@validation` `@payment`
- **Story:** checkout
- **Acceptance criterion:** Buy now pay later cannot be confirmed without choosing the instalments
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
| 4 | Choose buyNowPayLater | `checkoutPage.choosePayment(paymentMethods.buyNowPayLater)` | The method's fields appear |
| 5 | Leave 'Choose your monthly installments' | `finishButton` | Disabled |

## Expected outcome

- The number of instalments is mandatory

## Cleanup

- Creates an e2e customer through the API; no order
