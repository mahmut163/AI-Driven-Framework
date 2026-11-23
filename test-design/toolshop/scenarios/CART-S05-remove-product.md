# CART-S05-remove-product

**removing a product updates the cart total**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@cart`
- **Story:** cart
- **Acceptance criterion:** Removing a product from the cart updates the cart total
- **Test data:** `items: Claw Hammer x1, Combination Pliers x1`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Claw Hammer x1 and Combination Pliers x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Click the red delete button on the Claw Hammer line | `checkoutPage.remove(name)` | Notification 'Product deleted.' |
| 4 | Read the cart | `cartLine / cartTotal` | No Claw Hammer line; total $14.15 |

## Expected outcome

- Products can be removed and the total follows

## Cleanup

- Anonymous carts only; nothing to clean

## Open questions

- The delete button has no text, label or test id (accessibility: screen readers announce nothing useful).
