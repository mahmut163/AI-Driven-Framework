# CAT-S10-search-case-insensitive

**searching is not case sensitive**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@search`
- **Story:** catalog
- **Acceptance criterion:** Searching is not case sensitive
- **Test data:** `term: 'PLIERS'`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Search for 'PLIERS' | `searchAndWait('PLIERS')` | The same products as for 'pliers' |

## Expected outcome

- Upper and lower case find the same products

## Cleanup

- None (read-only scenario).
