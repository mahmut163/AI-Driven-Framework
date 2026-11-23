# PDP-S05-out-of-stock

**an out of stock product cannot be added to the cart**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@product` `@negative` `@cart`
- **Story:** product-detail
- **Acceptance criterion:** An out of stock product shows the label and cannot be added to the cart
- **Test data:** `product: products.longNosePliers (seeded as out of stock)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Search for 'Long Nose Pliers' and open it | `productListPage.openProduct(products.longNosePliers.name)` | The product page opens |
| 2 | Look at the stock information | `productDetailPage.outOfStock` | 'Out of stock' in red |
| 3 | Try the purchase controls | `productDetailPage.addToCartButton, quantityInput, increase/decreaseQuantityButton` | All four are disabled |

## Expected outcome

- A product that is not in stock cannot be bought

## Cleanup

- None (read-only scenario).

## Open questions

- Stock comes from the shared site's data; if someone restocks the product the test data must change, not the test
