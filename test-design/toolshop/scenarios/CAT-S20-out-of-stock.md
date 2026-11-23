# CAT-S20-out-of-stock

**out of stock products are marked in the list**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog`
- **Story:** catalog
- **Acceptance criterion:** Out of stock products are marked in the list
- **Test data:** `products: an out-of-stock and an in-stock product from api.listing() (inStock), found by search`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- Expected values come from the API at run time (api.listing): visitors of the shared site add products and change categories, brands and stock

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and search for the out-of-stock product | `searchAndWait(name)` | Its card says 'Out of stock' |
| 2 | Search for the in-stock product | `searchAndWait(name)` | Its card has no 'Out of stock' label |

## Expected outcome

- Shoppers see availability before opening a product

## Cleanup

- None (read-only scenario).
