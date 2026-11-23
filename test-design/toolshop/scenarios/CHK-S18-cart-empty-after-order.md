# CHK-S18-cart-empty-after-order

**after an order the cart is empty**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@checkout`
- **Story:** checkout
- **Acceptance criterion:** After an order the cart is empty
- **Test data:** `payment: Cash on Delivery`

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
| 4 | Pay with Cash on Delivery | `payWith(paymentMethods.cashOnDelivery)` | Invoice number shown |
| 5 | Open the cart again | `checkoutPage.open()` | No header counter, no product lines, no 'Proceed to checkout' button |

## Expected outcome

- An order empties the cart

## Cleanup

- Places a real order on the test's own e2e account (the site has no order deletion)

## Open questions

- The 'cart is empty' message itself does not appear here: after an order the browser has no cart, which hits the blank-page bug of CART-S15.
