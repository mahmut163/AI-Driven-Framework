# CHK-S03-guest-order

**a guest can place a cash-on-delivery order**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@checkout` `@smoke`
- **Story:** checkout
- **Acceptance criterion:** A guest can place a cash-on-delivery order and gets an invoice number
- **Test data:** `guest: buildGuest() (e2e-guest-<time>@example.com)` `address: buildAddress() (Austria 1010, house 1)` `payment: Cash on Delivery`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Claw Hammer x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Proceed and continue as guest with an e2e email and name | `continueAsGuest(guest)` | 'Continuing as guest: e2e Guest... (e2e-guest-...@example.com)' |
| 4 | Proceed, enter the address | `proceedAsGuestButton / enterAddress(buildAddress())` | Step 4 'Payment' |
| 5 | Pay with Cash on Delivery: 'Check payment', then 'Confirm' | `payWith(paymentMethods.cashOnDelivery)` | 'Thanks for your order! Your invoice number is INV-...' |

## Expected outcome

- Buying without an account works end to end

## Cleanup

- Places a real guest order with an e2e email address
