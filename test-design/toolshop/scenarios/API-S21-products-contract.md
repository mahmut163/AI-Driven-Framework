# API-S21-products-contract

**every listed product has the fields the shop shows**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@api` `@contract`
- **Story:** api-products
- **Acceptance criterion:** Every listed product has an id, name, price, brand and category
- **Test data:** —

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Read the first page of products | `GET products` | Every product has id, name, a numeric price, brand.name and category.name |

## Expected outcome

- The UI can rely on the response shape

## Cleanup

- None (read-only scenario).
