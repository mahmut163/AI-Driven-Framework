# CAT-S03-previous-page

**going to the previous page shows the first page again**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@pagination`
- **Story:** catalog
- **Acceptance criterion:** Going to the previous page shows the first page again
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Note the products of page 1, then open page 2 | `goToPage(2)` | Other products |
| 3 | Click 'Previous' | `goToPreviousPage()` | Exactly the products of page 1 again, in the same order |

## Expected outcome

- Paging back and forth is stable

## Cleanup

- None (read-only scenario).
