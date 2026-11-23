# API-S27-products-unknown-product

**an unknown product id answers 404**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-products
- **Acceptance criterion:** An unknown product id answers 404
- **Test data:** `id: unknownProductId`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Read a product id that does not exist | `GET products/{id}` | 404; 'Requested item not found' |

## Expected outcome

- Missing products are reported clearly

## Cleanup

- None (read-only scenario).
