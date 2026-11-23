# CHK-S11-card-expired

**a credit card that expired last month is refused**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@checkout` `@negative` `@boundary` `@payment`
- **Story:** checkout
- **Acceptance criterion:** A credit card that expired last month is refused
- **Test data:** `expiry: cardExpiry(-1) (last month)`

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
| 5 | Fill a valid card that expired last month | `fillCreditCard(buildCreditCard({ expiry: cardExpiry(-1) }))` | 'Expiration date must be in the future.' |
| 6 | Look at the finish button | `finishButton` | Disabled |

## Expected outcome

- Expired cards are refused

## Cleanup

- Creates an e2e customer through the API; no order
