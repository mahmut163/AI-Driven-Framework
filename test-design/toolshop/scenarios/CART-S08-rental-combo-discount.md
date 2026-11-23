# CART-S08-rental-combo-discount

**a rental together with a bought product gets the rental discount**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@cart` `@calculation` `@business-rule`
- **Story:** cart
- **Acceptance criterion:** A rental together with a bought product gets the 15% discount on the whole cart
- **Test data:** `items: Claw Hammer x2 ($22.96) + Excavator x1 ($136.50, rental)` `rule: rules.rentalComboDiscountPercent (15)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Claw Hammer x2 and Excavator x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Read the summary rows | `cartSummaryLabels / cartSubtotal / cartDiscount / cartTotal` | Subtotal $159.46; 'Discount (15%)' - $23.92; Total $135.54 |

## Expected outcome

- Buying and renting in one order gives 15% off the whole cart

## Cleanup

- Anonymous carts only; nothing to clean

## Open questions

- Source (API CartService::updateCartDiscounts): 15% when the cart has at least one rental and one bought product. The discount applies to the rental's hourly price too; is that intended?
