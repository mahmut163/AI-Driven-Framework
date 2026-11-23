# API-S25-products-search-no-match

**a search without matches returns an empty list**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-products
- **Acceptance criterion:** A search without matches returns an empty list
- **Test data:** `term: searchTerms.noMatch`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Search for a term no product has | `GET products/search` | 200; data is empty |

## Expected outcome

- No match is not an error

## Cleanup

- None (read-only scenario).
