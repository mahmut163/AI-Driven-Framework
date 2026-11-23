# CAT-S13-clear-search

**clearing the search shows the full product list again**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@search`
- **Story:** catalog
- **Acceptance criterion:** Clearing the search shows the full product list again
- **Test data:** `term: 'pliers'`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Search for 'pliers' | `searchAndWait('pliers')` | 4 results, no pagination |
| 3 | Click the 'X' next to the search box | `clearSearch()` | No caption; 9 cards; pagination is back |

## Expected outcome

- The search can be undone

## Cleanup

- None (read-only scenario).
