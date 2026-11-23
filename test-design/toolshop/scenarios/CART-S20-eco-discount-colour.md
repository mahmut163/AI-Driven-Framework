# CART-S20-eco-discount-colour

**the eco discount in the cart is shown in green**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@cart` `@visual` `@discount`
- **Story:** cart
- **Acceptance criterion:** The eco discount in the cart is shown in green, like a saving
- **Test data:** `cart: 2 x Safety Goggles (CO2 B) + 1 x Claw Hammer (D)` `colour: rules.successColor rgb(25, 135, 84)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- The cart is filled through the API (seedCart); prices are today's prices from the API (liveProducts)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the cart | `checkoutPage.open()` | The cart step is shown |
| 2 | Read the eco discount amount's colour | `cartEcoDiscount toHaveCSS('color')` | Green, as on the invoice |

## Expected outcome

- A saving looks like a saving

## Cleanup

- Nothing to delete: an anonymous cart without an order
