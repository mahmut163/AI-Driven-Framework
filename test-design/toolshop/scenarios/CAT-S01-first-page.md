# CAT-S01-first-page

**the product list shows a page of nine products with name and price**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@catalog`
- **Story:** catalog
- **Acceptance criterion:** The product list shows a page of nine products, each with a name and a price
- **Test data:** `perPage: rules.productsPerPage (9)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Count the product cards and read their prices | `productCards / productPrices` | 9 cards, each with a name and a price like $14.15 |

## Expected outcome

- The list shows complete product cards, nine per page

## Cleanup

- None (read-only scenario).
