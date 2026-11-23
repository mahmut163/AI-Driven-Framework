# CART-S17-unit-price

**each cart line shows the unit price and the line total is unit price times quantity**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@cart` `@money`
- **Story:** cart
- **Acceptance criterion:** Each cart line shows the unit price, and the line total is the unit price times the quantity
- **Test data:** `cart: 3 x Claw Hammer + 2 x Safety Goggles`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- The cart is filled through the API (seedCart); prices are today's prices from the API (liveProducts)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the cart | `checkoutPage.open()` | The cart step is shown |
| 2 | Read each line's Price and Total | `unitPriceOf / linePriceOf` | Price = today's product price; Total = price x quantity |

## Expected outcome

- The unit price the customer sees is the shop's price

## Cleanup

- Nothing to delete: an anonymous cart without an order
