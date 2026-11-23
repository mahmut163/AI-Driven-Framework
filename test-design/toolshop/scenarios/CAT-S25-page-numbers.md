# CAT-S25-page-numbers

**a page number opens that page and the arrows stop at the first and the last page**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@catalog` `@boundary`
- **Story:** catalog
- **Acceptance criterion:** A page number opens that page, the last page fits the product count, and the arrows do nothing at the first and the last page
- **Test data:** `pages: ceil(api.listing().length / 9)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- Expected values come from the API at run time (api.listing): visitors of the shared site add products and change categories, brands and stock

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The first page of products |
| 2 | Count the page numbers | `pageNumberButtons` | As many as the products need |
| 3 | Look at « on page 1 | `previousPageItem` | Switched off (its list item is 'disabled') |
| 4 | Press the last page number | `goToPage(last)` | That page is current; it holds the remaining products |
| 5 | Look at » on the last page | `nextPageItem` | Switched off |

## Expected outcome

- Every product can be reached, and the arrows never lead off the list

## Cleanup

- None (read-only scenario).

## Open questions

- First run (2026-11-23): a click on « at page 1 is taken by the disabled list item, so the arrow cannot be used; the test checks that it is switched off instead of clicking it.
- Accessibility note: the switched-off arrow buttons have no disabled or aria-disabled state, so a screen reader still announces them as active buttons.
