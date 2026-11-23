# API-S26-products-product-detail

**one product is returned with its price and specifications**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@api`
- **Story:** api-products
- **Acceptance criterion:** One product is returned with price, brand, category and specifications
- **Test data:** `product: Claw Hammer; oracle: the product list (GET /products)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Read Claw Hammer by its id from the product list | `GET products/{id}` | 200; the same id, name and price as in the product list; a brand and a category; every specification has a name and a value |

## Expected outcome

- The product page has its data

## Cleanup

- None (read-only scenario).

## Open questions

- No fixed category/brand values: visitors of the shared site edit them (on 2026-11-20 Combination Pliers had been moved from Pliers to Hand Tools).
