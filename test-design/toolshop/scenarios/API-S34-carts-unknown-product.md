# API-S34-carts-unknown-product

**an unknown product cannot be added (422)**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-carts
- **Acceptance criterion:** Only existing products can be added
- **Test data:** `product_id: unknownProductId`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new empty cart is created through the API (setup.createCart())

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Add a product id that does not exist | `POST carts/{id}` | 422; 'The selected product id is invalid.' |

## Expected outcome

- The cart holds only real products

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
