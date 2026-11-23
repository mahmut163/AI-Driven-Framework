# API-S24-products-search-case

**search ignores upper and lower case**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@api`
- **Story:** api-products
- **Acceptance criterion:** Search is not case sensitive
- **Test data:** `terms: 'pliers' and 'PLIERS'`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Search for 'pliers' and for 'PLIERS' | `GET products/search` | Both find the same number of products |

## Expected outcome

- Case does not matter

## Cleanup

- None (read-only scenario).
