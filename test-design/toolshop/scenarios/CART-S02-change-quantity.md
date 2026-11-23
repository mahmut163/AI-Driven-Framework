# CART-S02-change-quantity

**changing a quantity updates the line total and the cart total**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@cart` `@calculation`
- **Story:** cart
- **Acceptance criterion:** Changing a quantity in the cart updates the line total and the cart total
- **Test data:** `item: Claw Hammer x1 -> 3`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Claw Hammer x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Type 3 into the quantity and leave the field | `checkoutPage.setQuantity(name, 3)` | Notification 'Product quantity updated.' |
| 4 | Read line and total | `linePriceOf / cartTotal` | Both $34.44 (3 x $11.48) |

## Expected outcome

- Quantities can be changed in the cart

## Cleanup

- Anonymous carts only; nothing to clean
