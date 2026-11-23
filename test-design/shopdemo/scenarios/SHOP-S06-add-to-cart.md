# SHOP-S06-add-to-cart

**product is added to the cart and the cart counter updates**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@smoke` `@cart`
- **Story:** purchase
- **Acceptance criterion:** A product can be added to the cart from its detail page and the cart counter updates
- **Test data:** `product: products.headphones` `quantity: 1`

## Preconditions

- Standard user is logged in (session saved by setup/auth.setup.ts)
- The cart is empty

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the product list and open the headphones product | `productListPage.openProduct(products.headphones.name)` | The product detail page opens |
| 2 | Add 1 item to the cart | `productDetailPage.addToCart(1)` | Notification 'Ürün sepete eklendi' appears |
| 3 | Look at the cart counter in the header | `productDetailPage.header.cartCount` | The counter shows 1 |

## Expected outcome

- Adding from the detail page puts the product in the cart

## Cleanup

- The cart lives in browser storage; nothing to clean
