# CAT-S06-sort-price-asc

**sorting by price low to high orders the prices ascending**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@catalog` `@sorting`
- **Story:** catalog
- **Acceptance criterion:** Sorting by price low to high orders the prices ascending
- **Test data:** `sort: Price (Low - High)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Choose 'Price (Low - High)' | `sortBy(...)` | Prices ascending ($3.55, $3.95, ...) |

## Expected outcome

- Cheapest first works

## Cleanup

- None (read-only scenario).
