# SHOP-S07-quantity-subtotal

**subtotal updates when the quantity changes in the cart**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@cart`
- **Story:** purchase
- **Acceptance criterion:** Changing a product's quantity in the cart updates the subtotal
- **Test data:** `product: products.headphones` `newQuantity: 3`

## Preconditions

- Standard user is logged in (session saved by setup/auth.setup.ts)
- The cart is empty
- Cart prepared without the UI: 1 x headphones (seedCart)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the cart | `cartPage.open()` | The cart has 1 line |
| 2 | Change the quantity of the first line to 3 | `cartPage.setQuantity(0, 3)` | Subtotal = 3 x 1.200 TL = 3.600 TL (computed from test data) |

## Expected outcome

- The subtotal follows the quantity

## Cleanup

- The cart lives in browser storage; nothing to clean
