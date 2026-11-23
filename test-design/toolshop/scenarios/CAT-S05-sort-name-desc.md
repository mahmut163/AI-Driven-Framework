# CAT-S05-sort-name-desc

**sorting by name Z to A orders the products in reverse alphabetical order**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@catalog` `@sorting`
- **Story:** catalog
- **Acceptance criterion:** Sorting by name Z to A orders the products in reverse alphabetical order
- **Test data:** `sort: Name (Z - A)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Choose 'Name (Z - A)' | `sortBy(...)` | The names are in reverse alphabetical order |

## Expected outcome

- Reverse alphabetical sorting works

## Cleanup

- None (read-only scenario).
