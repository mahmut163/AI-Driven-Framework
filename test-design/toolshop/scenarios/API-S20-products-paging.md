# API-S20-products-paging

**the product list is paged with the page size of the shop**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@api` `@smoke`
- **Story:** api-products
- **Acceptance criterion:** The product list is paged, nine products per page
- **Test data:** `perPage: rules.productsPerPage (9)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Read page 1 of the products | `GET products?page=1` | 200; current_page 1, per_page 9, 9 products; last_page = ceil(total / 9) |

## Expected outcome

- Paging metadata is consistent

## Cleanup

- None (read-only scenario).
