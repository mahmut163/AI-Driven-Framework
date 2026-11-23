# CART-S15-empty-cart

**an empty cart shows a message and no checkout button**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@cart` `@negative`
- **Story:** cart
- **Acceptance criterion:** An empty cart shows a message and no checkout button
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 2 | Look at step 1 | `emptyCartMessage / proceedFromCartButton` | 'The cart is empty. Nothing to display.'; no 'Proceed to checkout' button |

## Expected outcome

- Nothing to check out without products

## Cleanup

- None (read-only scenario).

## Open questions

- KNOWN BUG (measured 2026-11-19): with no cart in the browser (a new visitor, or right after an order) step 1 stays BLANK: no message, no table. The page logs 'TypeError: Cannot read properties of null (reading 'cart_items')' hundreds of times (the template reads cart.cart_items while the cart is null). The message appears only for a cart whose last item was removed (CART-S06). The test is marked test.fail until fixed.
