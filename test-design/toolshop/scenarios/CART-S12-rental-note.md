# CART-S12-rental-note

**a rental in the cart says that its price is per hour**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@cart` `@usability`
- **Story:** cart
- **Acceptance criterion:** A rental in the cart says that its price is per hour
- **Test data:** `item: Excavator x1`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Excavator x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Read under the product name | `rentalNoteOf(name)` | 'Item for rent, price per hour' |

## Expected outcome

- Customers see that a rental is charged per hour

## Cleanup

- Anonymous carts only; nothing to clean

## Open questions

- The quantity column then means hours, but its header still says 'Quantity'.
