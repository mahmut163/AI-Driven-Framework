# CHK-S15-gift-card-invalid

**gift card details in the wrong format are refused field by field**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@checkout` `@negative` `@validation` `@payment`
- **Story:** checkout
- **Acceptance criterion:** Gift card details in the wrong format are refused field by field
- **Test data:** `card: giftCards.invalid ('E2E-SHORT', 'E2E')`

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
| 4 | Choose giftCard | `checkoutPage.choosePayment(paymentMethods.giftCard)` | The method's fields appear |
| 5 | Fill a short number with a hyphen and a 3-character code | `fillGiftCard(giftCards.invalid)` | '...exactly 16 letters and/or digits.' and '...exactly 4 letters and/or digits.' |
| 6 | Look at the finish button | `finishButton` | Disabled |

## Expected outcome

- Each wrong field is named

## Cleanup

- Creates an e2e customer through the API; no order

## Open questions

- The fields cut input at 16 and 4 characters (maxlength), so a too-long value cannot even be typed; only too-short or wrong-character values reach the check (found in the first run: a 5-character code was cut to 4 and accepted).
