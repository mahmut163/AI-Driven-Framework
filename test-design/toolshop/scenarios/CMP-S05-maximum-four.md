# CMP-S05-maximum-four

**no more than the maximum number of products can be compared**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@comparison` `@negative` `@boundary`
- **Story:** comparison
- **Acceptance criterion:** At most 4 products can be compared at once
- **Test data:** `products: Combination Pliers, Pliers, Bolt Cutters, Slip Joint Pliers, Claw Hammer` `maximum: rules.maxComparedProducts (4)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Press Compare on five different products, one after another | `selectForComparison(productListPage, productDetailPage, [5 products])` | The bar shows '4 product(s) selected' |
| 2 | Press 'Compare Now' | `productDetailPage.comparisonBar.compareNow()` | The comparison page (/comparison) opens |
| 3 | Count the compared products | `comparisonPage.productNames` | 4 products |

## Expected outcome

- The comparison is capped at four products

## Cleanup

- The selection lives in the browser session; it is discarded with it

## Open questions

- The fifth click is ignored without any message (seen during exploration). The user should be told the limit is 4.
