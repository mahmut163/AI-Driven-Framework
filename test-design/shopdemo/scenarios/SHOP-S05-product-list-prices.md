# SHOP-S05-product-list-prices

**products are listed with their prices**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog`
- **Story:** purchase
- **Acceptance criterion:** A logged-in user sees the products with their prices in the product list
- **Test data:** `products: products.* (catalog.ts)`

## Preconditions

- Standard user is logged in (session saved by setup/auth.setup.ts)
- The cart is empty

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the product list | `productListPage.open()` | Product cards are shown |
| 2 | Count the product cards | `productListPage.productCards` | As many cards as products in the catalog test data (3) |
| 3 | Check each product card's price | `productListPage.card(name)` | Each card shows its catalog price in '1.200 TL' format (formatPrice) |

## Expected outcome

- Every product is listed with the correct price

## Cleanup

- None (read-only scenario).
