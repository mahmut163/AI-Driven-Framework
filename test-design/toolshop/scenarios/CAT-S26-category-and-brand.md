# CAT-S26-category-and-brand

**a category and a brand together show only products of both**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@filters`
- **Story:** catalog
- **Acceptance criterion:** A category and a brand together show only the products of both
- **Test data:** `category: catalog.pliersCategory (Pliers)` `brand: the brand of the first Pliers product today` `oracle: api.listing({ category, brand })`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- Expected values come from the API at run time (api.listing): visitors of the shared site add products and change categories, brands and stock

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The first page of products |
| 2 | Tick the category and the brand | `toggleFilter() x2` | Only products of that category and that brand, as the API lists them |

## Expected outcome

- Filters narrow the list together

## Cleanup

- None (read-only scenario).
