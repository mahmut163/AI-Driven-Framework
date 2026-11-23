# CART-S06-remove-last-product

**removing the last product leaves an empty cart**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@cart`
- **Story:** cart
- **Acceptance criterion:** Removing the last product leaves an empty cart
- **Test data:** `item: Claw Hammer x1`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Claw Hammer x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Delete the only line | `checkoutPage.remove(name)` | 'The cart is empty. Nothing to display.'; no 'Proceed to checkout' button |

## Expected outcome

- An empty cart cannot be checked out

## Cleanup

- Anonymous carts only; nothing to clean
