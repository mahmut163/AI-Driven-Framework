# CAT-S09-search-caption-and-count

**a search shows the searched term and how many products were found**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@catalog` `@search`
- **Story:** catalog
- **Acceptance criterion:** A search shows the searched term and how many products were found
- **Test data:** `term: searchTerms.pliers ('pliers')` `expected: what the API search finds for 'pliers' (api.searchNames)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Search for 'pliers' | `searchAndWait('pliers')` | 'Searched for: pliers'; '<n> products found for 'pliers''; exactly the products the API search finds |

## Expected outcome

- Search results are explained and counted

## Cleanup

- None (read-only scenario).

## Open questions

- After a search the search box is emptied, so the user cannot adjust the term; the term is only shown in the caption.
- The search matches product names only: Bolt Cutters is in the Pliers category but not found by 'pliers'.
