# CHK-S07-bank-transfer

**bank transfer with valid details places the order**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@checkout` `@payment`
- **Story:** checkout
- **Acceptance criterion:** Bank transfer with valid details places the order
- **Test data:** `details: bankTransfers.valid (Test Bank / e2e O'Neil-Test Jr. / 123456789)`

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
| 4 | Choose bankTransfer | `checkoutPage.choosePayment(paymentMethods.bankTransfer)` | The method's fields appear |
| 5 | Fill bank name, account name, account number | `fillBankTransfer(bankTransfers.valid)` | No field errors |
| 6 | 'Check payment', then 'Confirm' | `placeOrder()` | 'Payment was successful', then the invoice number INV-... |

## Expected outcome

- Bank transfer orders go through; apostrophes, periods and hyphens are allowed in the account name

## Cleanup

- Places a real order on the test's own e2e account (the site has no order deletion)
