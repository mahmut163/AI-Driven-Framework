# API-S28-products-filter-brand

**filtering by brand returns only that brand**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@api`
- **Story:** api-products
- **Acceptance criterion:** Filtering by brand returns only that brand's products
- **Test data:** `brand: catalog.smallBrand (MightyCraft Hardware)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Look up the brand id | `GET brands` | MightyCraft Hardware is listed |
| 2 | List its products | `GET products?by_brand=<id>` | Only MightyCraft Hardware products; at least one, fewer than all products |

## Expected outcome

- The brand filter works

## Cleanup

- None (read-only scenario).

## Open questions

- The API has 10 products of this brand; the shop shows 9 because it also applies the default $1-$100 price range.
