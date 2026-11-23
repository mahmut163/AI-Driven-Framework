# CART-S11-eco-boundary

**exactly half eco-friendly items get no eco discount**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@cart` `@business-rule` `@boundary`
- **Story:** cart
- **Acceptance criterion:** Exactly half of the items rated CO2 A or B gets no eco discount
- **Test data:** `items: Safety Goggles x1 (CO2 B) + Claw Hammer x1 (CO2 D): exactly 1 of 2 eco`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Safety Goggles x1 and Claw Hammer x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Read the summary | `cartEcoDiscount / cartTotal` | No eco discount row; total $35.74 |

## Expected outcome

- The share must be MORE than half

## Cleanup

- Anonymous carts only; nothing to clean
