# API-S23-products-search

**searching finds every product whose name contains the term**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@api`
- **Story:** api-products
- **Acceptance criterion:** Search finds every product whose name contains the term
- **Test data:** `term: searchTerms.pliers` `expected: catalog.pliersSearchResults`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Search for 'pliers' | `GET products/search?q=pliers` | 200; exactly the products whose name contains 'pliers' (oracle: the full product list from the API, since the shared catalog changes) |

## Expected outcome

- Search matches product names

## Cleanup

- None (read-only scenario).
