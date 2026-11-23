# PDP-S08-unknown-product

**an unknown product address shows no product and nothing to buy**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@product` `@negative`
- **Story:** product-detail
- **Acceptance criterion:** An unknown product address shows no product and nothing to buy
- **Test data:** `id: unknownProductId (01AAAAAAAAAAAAAAAAAAAAAAAA)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open /product/<unknown id> directly | `productDetailPage.openById(unknownProductId)` | The page loads (the 'Related products' heading is shown) |
| 2 | Look for the product | `productDetailPage.productName, addToCartButton` | No product name and no Add to cart button |

## Expected outcome

- A wrong address never offers something to buy

## Cleanup

- None (read-only scenario).

## Open questions

- The page stays empty without a 'product not found' message. Old links (product ids change when the site resets) lead here; a message would help the user.
