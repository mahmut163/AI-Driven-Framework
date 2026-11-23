# CAT-S24-card-co2-rating

**every product card highlights the CO2 rating the shop holds for it**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog`
- **Story:** catalog
- **Acceptance criterion:** Every product card highlights the rating the shop holds for that product
- **Test data:** `oracle: api.listing() co2Rating by name`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- Expected values come from the API at run time (api.listing): visitors of the shared site add products and change categories, brands and stock

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The first page of products |
| 2 | Read the highlighted CO₂ letter of each card | `co2RatingOf(name)` | The product's rating from the API |

## Expected outcome

- The rating the customer sees is the product's rating

## Cleanup

- None (read-only scenario).
