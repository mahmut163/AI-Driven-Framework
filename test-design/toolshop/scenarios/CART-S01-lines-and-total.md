# CART-S01-lines-and-total

**the cart lists every product with its price, quantity and line total**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@cart` `@calculation`
- **Story:** cart
- **Acceptance criterion:** The cart lists every product with its unit price, quantity and line total, and the total of all lines
- **Test data:** `items: Claw Hammer x2 ($11.48), Combination Pliers x1 ($14.15)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Claw Hammer x2 and Combination Pliers x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Read each line | `productTitles / quantityOf / linePriceOf` | Claw Hammer: quantity 2, line $22.96; Combination Pliers: quantity 1, line $14.15 |
| 4 | Read the total | `cartTotal` | $37.11 (sum of the lines) |

## Expected outcome

- Line totals and the cart total are computed from the unit prices

## Cleanup

- Anonymous carts only; nothing to clean

## Open questions

- The 'Price' column shows the product's list price even when a location discount applies; the discounted price is shown below it.
