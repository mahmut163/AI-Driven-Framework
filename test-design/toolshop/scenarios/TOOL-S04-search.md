# TOOL-S04-search

**search lists only matching products with their prices**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@catalog`
- **Story:** purchase
- **Acceptance criterion:** Searching lists only products whose name contains the search term, with their prices
- **Test data:** `term: searchTerms.clawHammer ('Claw Hammer')`

## Preconditions

- A demo customer is logged in (session saved by setup/auth.setup.ts)
- The cart is empty

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | Product cards are shown |
| 2 | Search for 'Claw Hammer' | `productListPage.search(term)` | At least one result is shown |
| 3 | Check every result name | `productListPage.resultNames()` | Every name contains 'Claw Hammer' |
| 4 | Check the Claw Hammer card | `productListPage.product(products.clawHammer.name)` | Price shown as $11.48 |

## Expected outcome

- Search returns only matching products, with prices

## Cleanup

- None (read-only scenario).
