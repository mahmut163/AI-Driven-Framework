# CART-S18-remove-by-keyboard

**the remove button can be reached by keyboard and has a name**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@cart` `@accessibility` `@known-bug`
- **Story:** cart
- **Acceptance criterion:** The remove button can be reached by keyboard and has a name for screen readers
- **Test data:** `cart: 1 x Claw Hammer`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- The cart is filled through the API (seedCart); prices are today's prices from the API (liveProducts)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the cart | `checkoutPage.open()` | The cart step is shown |
| 2 | Focus the quantity field and press Tab | `keyboard Tab` | The remove button of that line has the focus |
| 3 | Read the button's accessible name | `toHaveAccessibleName` | Not empty |
| 4 | Press Enter | `keyboard Enter` | The line is removed |

## Expected outcome

- Keyboard and screen-reader users can remove a product

## Cleanup

- Nothing to delete: an anonymous cart without an order

## Open questions

- Known bug (checked on 2026-11-20): the button is an <a> without href, text or aria-label; it cannot take focus. Marked test.fail until fixed.
