# CAT-S11-search-no-match

**a search without a match says that no products were found**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@catalog` `@search` `@negative`
- **Story:** catalog
- **Acceptance criterion:** A search without a match says that no products were found
- **Test data:** `term: searchTerms.noMatch ('e2e-no-such-tool')`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Search for a term no product has | `searchAndWait(...)` | 'There are no products found.'; '0 products found for '...''; no cards |

## Expected outcome

- An empty result is explained

## Cleanup

- None (read-only scenario).
