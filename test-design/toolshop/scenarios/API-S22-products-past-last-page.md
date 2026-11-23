# API-S22-products-past-last-page

**a page past the last one is empty, not an error**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@api` `@negative` `@boundary`
- **Story:** api-products
- **Acceptance criterion:** A page after the last one is empty
- **Test data:** —

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Read last_page + 1 | `GET products?page=<last+1>` | 200; data is empty |

## Expected outcome

- Paging past the end is harmless

## Cleanup

- None (read-only scenario).
