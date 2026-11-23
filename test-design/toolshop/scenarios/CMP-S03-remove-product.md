# CMP-S03-remove-product

**removing a product from the comparison leaves the others**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@comparison`
- **Story:** comparison
- **Acceptance criterion:** Removing a product from the comparison leaves the others
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open Combination Pliers and press Compare, then open Long Nose Pliers and press Compare | `selectForComparison(productListPage, productDetailPage, [...])` | The comparison bar shows '2 product(s) selected' |
| 2 | Press 'Compare Now' | `productDetailPage.comparisonBar.compareNow()` | The comparison page (/comparison) opens |
| 3 | Press × above Long Nose Pliers | `comparisonPage.removeProduct('Long Nose Pliers')` | Only the Combination Pliers column is left |

## Expected outcome

- A single product can be removed

## Cleanup

- The selection lives in the browser session; it is discarded with it
