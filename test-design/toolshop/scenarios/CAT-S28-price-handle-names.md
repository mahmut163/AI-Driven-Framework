# CAT-S28-price-handle-names

**the price range handles are named for screen readers**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@catalog` `@accessibility` `@known-bug`
- **Story:** catalog
- **Acceptance criterion:** The two price handles are named for screen readers
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- Expected values come from the API at run time (api.listing): visitors of the shared site add products and change categories, brands and stock

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The first page of products |
| 2 | Read the accessible names of both handles | `toHaveAccessibleName` | Each name says which price it sets |

## Expected outcome

- A screen-reader user knows which handle sets which price

## Cleanup

- None (read-only scenario).

## Open questions

- Known bug (checked on 2026-11-23): the names are 'ngx-slider' and 'ngx-slider-max'. Marked test.fail until fixed.
