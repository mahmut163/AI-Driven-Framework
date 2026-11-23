# CHK-S17-bnpl

**buy now pay later with instalments places the order**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@checkout` `@payment`
- **Story:** checkout
- **Acceptance criterion:** Buy now pay later with instalments places the order
- **Test data:** `instalments: instalments.three ('3 Monthly Installments')`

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
| 5 | Choose 3 monthly instalments | `chooseInstalments(instalments.three)` | Selected |
| 6 | 'Check payment', then 'Confirm' | `placeOrder()` | 'Payment was successful', then the invoice number |

## Expected outcome

- Instalment orders go through

## Cleanup

- Places a real order on the test's own e2e account (the site has no order deletion)

## Open questions

- The page does not show the monthly amount for the chosen instalments.
