# SHOP-S08-coupon-discount

**INDIRIM10 coupon takes 10 percent off the subtotal**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@cart` `@pricing`
- **Story:** purchase
- **Acceptance criterion:** Applying the INDIRIM10 coupon deducts 10% from the cart total
- **Test data:** `coupon: coupons.welcome10 (INDIRIM10, 10%)` `product: products.headphones` `quantity: 2`

## Preconditions

- Standard user is logged in (session saved by setup/auth.setup.ts)
- The cart is empty
- Cart prepared without the UI: 2 x headphones (seedCart)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the cart | `cartPage.open()` | Subtotal is 2.400 TL |
| 2 | Apply coupon INDIRIM10 | `cartPage.applyCoupon(coupon.code)` | Discount line shows 240 TL (10% of the subtotal) |
| 3 | Check the totals | `cartPage.subtotal / discount / total` | Subtotal 2.400 TL, discount 240 TL, total 2.160 TL |

## Expected outcome

- The coupon reduces the total by exactly 10%

## Cleanup

- The cart lives in browser storage; nothing to clean
