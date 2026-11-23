# CAT-S07-sort-price-desc

**sorting by price high to low orders the prices descending**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@sorting`
- **Story:** catalog
- **Acceptance criterion:** Sorting by price high to low orders the prices descending
- **Test data:** `sort: Price (High - Low)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Choose 'Price (High - Low)' | `sortBy(...)` | Prices descending |

## Expected outcome

- Most expensive first works

## Cleanup

- None (read-only scenario).
