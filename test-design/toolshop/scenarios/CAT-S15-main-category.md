# CAT-S15-main-category

**selecting a main category selects all of its subcategories**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@filter`
- **Story:** catalog
- **Acceptance criterion:** Selecting a main category selects all of its subcategories
- **Test data:** `category: catalog.handTools (Hand Tools: 7 subcategories)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Tick 'Hand Tools' | `toggleFilter('Hand Tools')` | Hammer, Hand Saw, Wrench, Screwdriver, Pliers, Chisels and Measures are ticked too |

## Expected outcome

- A main category covers its subcategories

## Cleanup

- None (read-only scenario).
