# CHK-S08-bank-transfer-invalid

**bank transfer details in the wrong format are refused field by field**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@checkout` `@negative` `@validation` `@payment`
- **Story:** checkout
- **Acceptance criterion:** Bank transfer details in the wrong format are refused field by field
- **Test data:** `details: bankTransfers.invalid (digits in bank name, '!' in account name, '-' in account number)`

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
| 5 | Fill the invalid details | `fillBankTransfer(bankTransfers.invalid)` | Three errors: bank name letters only; account name allowed characters; account number numeric |
| 6 | Look at the finish button | `finishButton` | Disabled |

## Expected outcome

- Each wrong field is named

## Cleanup

- Creates an e2e customer through the API; no order
