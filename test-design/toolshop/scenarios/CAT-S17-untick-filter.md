# CAT-S17-untick-filter

**unticking a filter shows the full product list again**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@filter`
- **Story:** catalog
- **Acceptance criterion:** Unticking a filter shows the full product list again
- **Test data:** `category: Pliers`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Tick 'Pliers' | `toggleFilter('Pliers')` | Only the 5 pliers products |
| 3 | Untick 'Pliers' | `toggleFilter('Pliers')` | The same first page as before filtering; pagination is back |

## Expected outcome

- Filters can be removed

## Cleanup

- None (read-only scenario).
