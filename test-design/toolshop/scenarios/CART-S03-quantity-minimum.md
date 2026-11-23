# CART-S03-quantity-minimum

**a quantity below the minimum is corrected to the minimum**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@cart` `@negative` `@boundary`
- **Story:** cart
- **Acceptance criterion:** A quantity below 1 is corrected to 1
- **Test data:** `item: Claw Hammer x2` `typed: rules.minQuantity - 1 (0)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Claw Hammer x2 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Type 0 into the quantity and leave the field | `checkoutPage.setQuantity(name, 0)` | The field shows 1 |
| 4 | Read the line total | `linePriceOf` | $11.48 (1 x unit price) |

## Expected outcome

- A line can never have less than 1 item

## Cleanup

- Anonymous carts only; nothing to clean

## Open questions

- The correction is silent: no message tells the user why 0 became 1. Removing is done with the delete button.
