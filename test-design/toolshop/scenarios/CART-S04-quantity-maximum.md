# CART-S04-quantity-maximum

**a quantity above the maximum is limited to the maximum with a warning**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@cart` `@negative` `@boundary`
- **Story:** cart
- **Acceptance criterion:** A quantity above 99 is limited to 99 with a warning
- **Test data:** `item: Slip Joint Pliers x1 ($9.17)` `typed: rules.maxQuantity + 1 (100)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Slip Joint Pliers x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Type 100 into the quantity and leave the field | `checkoutPage.setQuantity(name, 100)` | Warning 'You can order at most 99 of this product.'; the field shows 99 |
| 4 | Read the line total | `linePriceOf` | $907.83 (99 x $9.17) |

## Expected outcome

- At most 99 of a product per order

## Cleanup

- Anonymous carts only; nothing to clean

## Open questions

- Amounts of $1,000 or more are shown with a thousands separator; a cheap product keeps this check simple.
