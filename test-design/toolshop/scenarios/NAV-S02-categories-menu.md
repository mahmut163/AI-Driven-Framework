# NAV-S02-categories-menu

**the categories menu lists every category and opens the category page**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@navigation` `@catalog`
- **Story:** navigation
- **Acceptance criterion:** The categories menu lists every category and opens the category page
- **Test data:** `menu: categoryMenu` `category: handTools`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and open 'Categories' | `header.categoriesMenu` | Hand Tools, Power Tools, Other, Special Tools, Rentals |
| 2 | Choose 'Hand Tools' | `header.categoryLink('hand-tools')` | /category/hand-tools opens titled 'Category: Hand Tools' with at least one product |

## Expected outcome

- Categories are reachable from the header

## Cleanup

- None (read-only scenario).
