# CAT-S14-filter-subcategory

**filtering by a subcategory shows exactly its products**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@catalog` `@filter`
- **Story:** catalog
- **Acceptance criterion:** Filtering by a subcategory shows exactly the products of that subcategory
- **Test data:** `category: Pliers; expected products from api.listing({ category })`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Tick 'Pliers' under 'By category' | `toggleFilter('Pliers')` | Exactly the products the API lists in the Pliers category, in the same order |

## Expected outcome

- The category filter shows the category's products and nothing else

## Cleanup

- None (read-only scenario).
