# CAT-S04-sort-name-asc

**sorting by name A to Z orders the products alphabetically**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@sorting`
- **Story:** catalog
- **Acceptance criterion:** Sorting by name A to Z orders the products alphabetically
- **Test data:** `sort: Name (A - Z)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Choose 'Name (A - Z)' | `sortBy(...)` | The names on the page are in alphabetical order (case-insensitive) |

## Expected outcome

- Alphabetical sorting works

## Cleanup

- None (read-only scenario).
