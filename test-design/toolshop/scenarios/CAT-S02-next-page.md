# CAT-S02-next-page

**the products are spread over pages and the next page shows other products**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@catalog` `@pagination`
- **Story:** catalog
- **Acceptance criterion:** The products are spread over pages and the next page shows other products
- **Test data:** `pages: ceil(products in the default list from the API / 9)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Look at the page buttons | `pageButton(pages) / pageButton(pages + 1)` | The last page button is there, no button after it |
| 3 | Click 'Next' | `goToNextPage()` | Other products than on page 1 |

## Expected outcome

- Every product is reachable through the pages

## Cleanup

- None (read-only scenario).
