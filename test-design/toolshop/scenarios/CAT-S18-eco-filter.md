# CAT-S18-eco-filter

**the eco-friendly filter shows only products with the eco badge**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@filter` `@sustainability`
- **Story:** catalog
- **Acceptance criterion:** The eco-friendly filter shows only products with the eco badge
- **Test data:** `filter: catalog.ecoFilterLabel`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Tick 'Show only eco-friendly products' | `toggleFilter(...)` | Every card on the page has the ECO badge |

## Expected outcome

- The eco filter keeps its promise

## Cleanup

- None (read-only scenario).
