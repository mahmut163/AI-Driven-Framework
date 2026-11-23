# API-S38-carts-unknown-cart

**an unknown cart answers 404**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-carts
- **Acceptance criterion:** An unknown cart answers 404
- **Test data:** `cart id: an id that does not exist`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Read an unknown cart | `GET carts/{id}` | 404 |
| 2 | Add a product to it | `POST carts/{id}` | 404; 'Cart not found' |

## Expected outcome

- Missing carts are reported clearly

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data

## Open questions

- The two endpoints word it differently: 'Requested item not found' (GET) and 'Cart not found' (POST).
