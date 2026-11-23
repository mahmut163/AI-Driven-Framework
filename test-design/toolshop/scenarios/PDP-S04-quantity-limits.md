# PDP-S04-quantity-limits

**a typed quantity outside the allowed range is corrected to the nearest limit**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@product` `@negative` `@boundary`
- **Story:** product-detail
- **Acceptance criterion:** A typed quantity outside 1-99 is corrected to the nearest limit
- **Test data:** `range: rules.minQuantity..rules.maxQuantity (1..99)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Search for 'Combination Pliers' on the home page and open it | `productListPage.openProduct(products.combinationPliers.name)` | The product page opens |
| 2 | Type 0 in the quantity field and leave it | `productDetailPage.typeQuantity(0)` | The field shows 1 |
| 3 | Type 100 in the quantity field and leave it | `productDetailPage.typeQuantity(100)` | The field shows 99 |

## Expected outcome

- Out-of-range quantities cannot be entered

## Cleanup

- None (read-only scenario).

## Open questions

- The value is corrected silently; should the user be told that 99 is the maximum?
