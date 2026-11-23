# CAT-S22-raise-max-price

**raising the maximum price lists the more expensive products too**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@filter` `@boundary`
- **Story:** catalog
- **Acceptance criterion:** Raising the maximum price lists the more expensive products too
- **Test data:** `product: the most expensive product up to the slider maximum, from the API`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Focus the upper price handle and press End | `raiseMaxPriceToLimit()` | The maximum becomes $200 |
| 3 | Sort by price high to low | `sortBy('Price (High - Low)')` | The most expensive product (above $100) comes first, with its price |

## Expected outcome

- All products can be reached by widening the price range

## Cleanup

- None (read-only scenario).

## Open questions

- The slider handles are named 'ngx-slider' and 'ngx-slider-max' for screen readers (the library's default), not 'Minimum price' / 'Maximum price'.
