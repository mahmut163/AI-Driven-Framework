# CMP-S04-clear-all

**clear all empties the comparison**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@comparison`
- **Story:** comparison
- **Acceptance criterion:** Clear all empties the comparison
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open Combination Pliers and press Compare, then open Long Nose Pliers and press Compare | `selectForComparison(productListPage, productDetailPage, [...])` | The comparison bar shows '2 product(s) selected' |
| 2 | Press 'Compare Now' | `productDetailPage.comparisonBar.compareNow()` | The comparison page (/comparison) opens |
| 3 | Press 'Clear All' | `comparisonPage.clearAllButton` | The table disappears; 'No products selected for comparison. Add products from the overview page.' |

## Expected outcome

- The whole selection can be cleared at once

## Cleanup

- None (read-only scenario).
