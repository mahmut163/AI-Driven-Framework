# TOOL-S06-cart-line-total

**cart line total is unit price times quantity**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@cart` `@pricing`
- **Story:** purchase
- **Acceptance criterion:** In the cart the line total is the unit price times the quantity
- **Test data:** `product: products.clawHammer ($11.48)` `quantity: 3`

## Preconditions

- A demo customer is logged in (session saved by setup/auth.setup.ts)
- The cart is empty

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open Claw Hammer and add 3 to the cart | `productListPage.openProduct(...), productDetailPage.addToCart(3)` | The cart counter shows 3 |
| 2 | Open the cart | `productDetailPage.header.openCart()` | The cart step of checkout is shown |
| 3 | Check the Claw Hammer line and the cart total | `checkoutPage.cartLine(name), checkoutPage.cartTotal` | Both show $34.44 (3 x $11.48, computed from test data) |

## Expected outcome

- Line total and cart total are unit price x quantity

## Cleanup

- The cart belongs to this browser session; it is discarded with it
