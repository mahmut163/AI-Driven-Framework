# TOOL-S05-add-to-cart-notification

**adding to the cart shows a notification and updates the counter**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@smoke` `@cart`
- **Story:** purchase
- **Acceptance criterion:** Adding a product to the cart shows a notification and the cart counter shows the added quantity
- **Test data:** `product: products.clawHammer` `quantity: 2`

## Preconditions

- A demo customer is logged in (session saved by setup/auth.setup.ts)
- The cart is empty

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Search for Claw Hammer and open its detail page | `productListPage.openProduct(products.clawHammer.name)` | The product detail page opens |
| 2 | Set quantity 2 and add to cart | `productDetailPage.addToCart(2)` | Notification 'Product added to shopping cart.' (messages.cart.productAdded) |
| 3 | Look at the cart counter in the header | `productDetailPage.header.cartQuantity` | The counter shows 2 |

## Expected outcome

- Adding a product is confirmed and counted

## Cleanup

- The cart belongs to this browser session; it is discarded with it
