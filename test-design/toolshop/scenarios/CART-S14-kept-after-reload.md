# CART-S14-kept-after-reload

**the cart is kept after the page is reloaded**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@cart` `@session`
- **Story:** cart
- **Acceptance criterion:** The cart is kept after the page is reloaded
- **Test data:** `item: Claw Hammer x2`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Claw Hammer x2 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Reload the page | `page.reload()` | Claw Hammer quantity still 2; header counter 2 |

## Expected outcome

- A reload does not lose the cart

## Cleanup

- Anonymous carts only; nothing to clean

## Open questions

- The cart id lives in sessionStorage: a new browser tab starts with an empty cart, and an anonymous cart is not moved to the account after login.
