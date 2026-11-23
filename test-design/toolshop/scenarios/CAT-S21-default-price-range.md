# CAT-S21-default-price-range

**by default only products up to the default maximum price are listed**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@filter` `@boundary`
- **Story:** catalog
- **Acceptance criterion:** By default only products up to the default maximum price are listed
- **Test data:** `range: rules.defaultMaxPrice ($100)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Sort by price high to low | `sortBy('Price (High - Low)')` | The most expensive listed product costs at most $100 ($89.55) |

## Expected outcome

- The default price range is applied

## Cleanup

- None (read-only scenario).

## Open questions

- 5 of the 50 products cost more than $100 (cordless drills, workbenches, random orbit sander) and never appear in the default list; nothing on the page says that a price filter is active. Is hiding them by default intended?
