# CAT-S23-sort-co2

**sorting by CO2 rating orders the ratings both ways, and the sort list has its six options**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@catalog` `@sorting`
- **Story:** catalog
- **Acceptance criterion:** Sorting by CO₂ rating A to E and E to A orders the ratings, and the sort list offers exactly its six options
- **Test data:** `oracle: api.listing({ sort: 'co2_rating,asc' | 'co2_rating,desc' }) first 9 ratings`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- Expected values come from the API at run time (api.listing): visitors of the shared site add products and change categories, brands and stock

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The first page of products |
| 2 | Read the sort list | `sortOptions` | Name (A - Z), Name (Z - A), Price (High - Low), Price (Low - High), CO₂ Rating (A - E), CO₂ Rating (E - A) |
| 3 | Sort by CO₂ Rating (A - E), then (E - A) | `sortBy()` | The highlighted ratings of the first page are the shop's first nine, in that order |

## Expected outcome

- The CO₂ sort options work, not only the name and price ones

## Cleanup

- None (read-only scenario).
