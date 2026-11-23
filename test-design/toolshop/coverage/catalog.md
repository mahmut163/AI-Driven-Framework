# Coverage map: Product list on the home page (/): paging, sorting, search, filters, price range

The product page, the category menu and the comparison have their own tests (PDP-S, NAV-S, CMP-S). Status:
**covered** (a test asserts it), **known bug** (a test asserts the right behaviour and is marked `test.fail`),
**not checked** (with the reason), **gap** (should be tested, no test yet), **finding** (the site looks wrong; seen on
the live page). Module tests: CAT-Sxx (`ui-tests/toolshop/specs/catalog.spec.ts`), API products tests. Source of
the element list: the live page (2026-11-23). Expected lists and counts come from the API at run time (visitors of
the shared site add products and change categories). Update this file in the same change as the tests.

## Product cards

| Field | What is right | Covered by | Status |
|---|---|---|---|
| Cards per page | 9 | CAT-S01, CAT-S19 | covered |
| Name and price | the product's name and `$0.00` price | CAT-S01, CAT-S21, CAT-S22 | covered |
| CO2 scale | shown on every card | CAT-S19 | covered |
| CO2 rating value | the highlighted letter is the product's rating (API `co2_rating`) | CAT-S24 | covered |
| Out of stock label | only on products that are out of stock | CAT-S20 | covered (products taken from the API by stock) |
| Eco badge | on eco-friendly products | CAT-S18 | covered |
| Image | alt text is the product name | - | not checked: the product page checks it (PDP-S01) |
| Compare button | adds the product to the comparison | CMP-S (comparison.spec.ts) | covered |
| Click on a card | opens the product page | PDP-S01.. | covered |

## Paging

| Behaviour | What is right | Covered by | Status |
|---|---|---|---|
| Next page | other products | CAT-S02 | covered |
| Previous page | the first page again | CAT-S03 | covered |
| A page number | that page opens and is marked as current | CAT-S25 | covered |
| First and last page | "«" does nothing on page 1, "»" does nothing on the last page | CAT-S25 | covered |
| Switched-off arrows for screen readers | announced as unavailable | - | **finding**, not asserted: the arrow buttons have no `disabled` / `aria-disabled`; only their list item is marked, so a screen reader announces an active button |
| Number of pages | products / 9, rounded up (from the API) | CAT-S25 | covered |

## Sorting

| Option | What is right | Covered by | Status |
|---|---|---|---|
| Name (A - Z) / (Z - A) | alphabetical / reverse | CAT-S04, CAT-S05 | covered |
| Price (Low - High) / (High - Low) | ascending / descending | CAT-S06, CAT-S07 | covered |
| Sort kept on the next page | yes | CAT-S08 | covered |
| CO₂ Rating (A - E) / (E - A) | ratings ascending / descending | CAT-S23 | covered |
| Option list | exactly these six options | CAT-S23 | covered |

## Search

| Behaviour | What is right | Covered by | Status |
|---|---|---|---|
| Caption and count | "Searched for: <term>", number found | CAT-S09 | covered |
| Case | not case sensitive | CAT-S10 | covered |
| No match | "no products found" | CAT-S11 | covered |
| Too short | not searched | CAT-S12 | covered |
| Reset | full list again | CAT-S13 | covered |

## Filters and price range

| Behaviour | What is right | Covered by | Status |
|---|---|---|---|
| Subcategory | exactly its products (API) | CAT-S14 | covered |
| Main category | selects all of its subcategories | CAT-S15 | covered |
| Brand | only that brand | CAT-S16 | covered |
| Untick | full list again | CAT-S17 | covered |
| Eco-friendly only | only eco products | CAT-S18 | covered |
| Category and brand together | products of that category AND that brand (API) | CAT-S26 | covered |
| Default price range | 1 - 100 | CAT-S21 | covered |
| Raise the maximum | more expensive products appear | CAT-S22 | covered |
| Raise the minimum | cheaper products disappear, the label above the handle shows the new minimum | CAT-S27 | covered |
| Slider names | the two handles are named for screen readers (minimum / maximum price) | CAT-S28 | known bug (`priceHandlesUnnamed`): their accessible names are "ngx-slider" and "ngx-slider-max", the component's internal names; a screen reader reads those |

## Closed from this map (2026-11-23)

CAT-S23..S28 added. CAT-S20 takes its products from the API by stock. The page object no longer finds the price
handles by their internal names, so the CAT-S28 fix cannot break it.
