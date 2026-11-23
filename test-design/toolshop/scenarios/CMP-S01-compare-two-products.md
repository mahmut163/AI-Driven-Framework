# CMP-S01-compare-two-products

**two products are compared side by side with price and availability**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@smoke` `@comparison`
- **Story:** comparison
- **Acceptance criterion:** Two products added from their pages are compared side by side with price and availability
- **Test data:** `products: products.combinationPliers ($14.15, in stock), products.longNosePliers ($14.24, out of stock)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open Combination Pliers and press Compare, then open Long Nose Pliers and press Compare | `selectForComparison(productListPage, productDetailPage, [...])` | The comparison bar shows '2 product(s) selected' |
| 2 | Press 'Compare Now' | `productDetailPage.comparisonBar.compareNow()` | The comparison page (/comparison) opens |
| 3 | Read the table header and the first rows | `comparisonPage.productNames, prices, availability` | Columns Combination Pliers \| Long Nose Pliers; prices $14.15 \| $14.24; availability In Stock \| Out of Stock |

## Expected outcome

- Products are compared with correct prices and stock

## Cleanup

- The selection lives in the browser session; it is discarded with it
