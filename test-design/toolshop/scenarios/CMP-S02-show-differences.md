# CMP-S02-show-differences

**show differences only hides the specifications the products share**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@comparison`
- **Story:** comparison
- **Acceptance criterion:** Show differences only hides the specifications the products share
- **Test data:** `same: comparedPliers.sameSpecifications` `different: comparedPliers.differentSpecifications`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open Combination Pliers and press Compare, then open Long Nose Pliers and press Compare | `selectForComparison(productListPage, productDetailPage, [...])` | The comparison bar shows '2 product(s) selected' |
| 2 | Press 'Compare Now' | `productDetailPage.comparisonBar.compareNow()` | The comparison page (/comparison) opens |
| 3 | Tick 'Show differences only' | `comparisonPage.showDifferencesOnly.check()` | Handle Material, Material and Warranty rows disappear; Length and Weight stay |

## Expected outcome

- Equal specifications can be hidden

## Cleanup

- The selection lives in the browser session; it is discarded with it

## Open questions

- Only specification rows are filtered: Category, CO2 Rating and Eco-Friendly stay visible even when equal (seen during exploration). Intended?
