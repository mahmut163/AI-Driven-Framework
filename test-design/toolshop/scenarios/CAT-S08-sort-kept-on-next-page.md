# CAT-S08-sort-kept-on-next-page

**the sort order is kept on the next page**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@sorting` `@pagination`
- **Story:** catalog
- **Acceptance criterion:** The sort order is kept when going to the next page
- **Test data:** `sort: Price (Low - High)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Sort by price low to high; note the last price of page 1 | `sortBy(...)` | Page 1 ascending |
| 3 | Click 'Next' | `goToNextPage()` | Page 2 is ascending too and starts at or above page 1's last price |

## Expected outcome

- Sorting applies to the whole list, not to one page

## Cleanup

- None (read-only scenario).
