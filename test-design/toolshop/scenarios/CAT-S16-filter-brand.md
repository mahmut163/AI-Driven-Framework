# CAT-S16-filter-brand

**filtering by a brand shows only the products of that brand**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@filter`
- **Story:** catalog
- **Acceptance criterion:** Filtering by a brand shows only that brand's products
- **Test data:** `brand: MightyCraft Hardware; expected count from api.listing({ brand })`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Tick 'MightyCraft Hardware' | `toggleFilter(...)` | 9 cards on one page, no pagination |

## Expected outcome

- The brand filter narrows the list

## Cleanup

- None (read-only scenario).

## Open questions

- Product cards do not show the brand, so a shopper cannot see why a product is listed; the test can only count.
