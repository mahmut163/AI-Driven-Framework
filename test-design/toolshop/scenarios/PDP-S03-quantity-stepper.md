# PDP-S03-quantity-stepper

**the quantity buttons change the quantity by one and never go below the minimum**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@product` `@boundary`
- **Story:** product-detail
- **Acceptance criterion:** The quantity buttons increase and decrease by one and never go below 1
- **Test data:** `minimum: rules.minQuantity (1)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Search for 'Combination Pliers' on the home page and open it | `productListPage.openProduct(products.combinationPliers.name)` | The product page opens |
| 2 | Press '-' while the quantity is 1 | `productDetailPage.decreaseQuantityButton` | Quantity stays 1 |
| 3 | Press '+' twice | `productDetailPage.increaseQuantityButton` | Quantity is 3 |
| 4 | Press '-' once | `productDetailPage.decreaseQuantityButton` | Quantity is 2 |

## Expected outcome

- The stepper moves by one and respects the lower limit

## Cleanup

- None (read-only scenario).
