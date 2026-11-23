# CART-S10-eco-discount

**more than half eco-friendly items get the eco discount**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@cart` `@calculation` `@business-rule`
- **Story:** cart
- **Acceptance criterion:** More than half of the items rated CO2 A or B gets the 5% eco discount
- **Test data:** `items: Safety Goggles x2 (CO2 B, $24.26) + Claw Hammer x1 (CO2 D): 2 of 3 items eco` `rule: rules.ecoDiscountPercent (5), share > rules.ecoShareThreshold (0.5)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Safety Goggles x2 and Claw Hammer x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Read the summary rows | `cartSummaryLabels / cartEcoDiscount / cartTotal` | Subtotal $60.00; 'Eco-Friendly Discount (5%)' - $3.00; Total $57.00 |

## Expected outcome

- Mostly eco-friendly carts get 5% off

## Cleanup

- Anonymous carts only; nothing to clean

## Open questions

- The eco discount is calculated only in the browser (cart.component.ts), not by the API. Does the invoice show the same total? (check in the Account/Invoices module)
