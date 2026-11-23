# CAT-S27-raise-min-price

**raising the minimum price hides the cheaper products and shows the new minimum**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@filters`
- **Story:** catalog
- **Acceptance criterion:** Raising the minimum price hides the cheaper products and shows the new minimum
- **Test data:** `step: Page Up on the lower handle (+20 on the 0-200 scale)` `oracle: api.listing({ minPrice, sort: 'price,asc' })`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- Expected values come from the API at run time (api.listing): visitors of the shared site add products and change categories, brands and stock

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The first page of products |
| 2 | Raise the lower handle with Page Up | `raiseMinPrice()` | The label above it shows the new minimum |
| 3 | Sort by price low to high | `sortBy()` | The cheapest product is the shop's cheapest at or above the minimum; no price below it |

## Expected outcome

- The lower end of the price range works too

## Cleanup

- None (read-only scenario).
