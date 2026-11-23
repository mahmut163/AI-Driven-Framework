# CAT-S19-co2-rating

**every product card shows its CO2 rating**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@catalog` `@sustainability`
- **Story:** catalog
- **Acceptance criterion:** Every product card shows its CO2 rating
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Look at each card | `co2Ratings` | Each of the 9 cards shows the A-E CO2 scale |

## Expected outcome

- The CO2 rating is visible for every product

## Cleanup

- None (read-only scenario).
