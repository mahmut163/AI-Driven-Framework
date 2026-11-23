# CART-S19-header-counter

**the header cart counter follows quantity changes and removals in the cart**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@cart`
- **Story:** cart
- **Acceptance criterion:** The header counter follows quantity changes and removals in the cart
- **Test data:** `cart: 1 x Claw Hammer + 2 x Safety Goggles`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- The cart is filled through the API (seedCart); prices are today's prices from the API (liveProducts)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the cart | `checkoutPage.open()` | The cart step is shown |
| 2 | Read the header counter | `header.cartQuantity` | 3 |
| 3 | Change the hammer to 3 | `setQuantity` | Counter 5 |
| 4 | Remove the goggles | `remove` | Counter 3 |

## Expected outcome

- The header always shows how many items are in the cart

## Cleanup

- Nothing to delete: an anonymous cart without an order
