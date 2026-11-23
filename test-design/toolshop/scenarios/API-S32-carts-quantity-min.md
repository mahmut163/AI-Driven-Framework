# API-S32-carts-quantity-min

**a quantity below the minimum is refused with 422**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative` `@boundary`
- **Story:** api-carts
- **Acceptance criterion:** The quantity must be at least 1
- **Test data:** `quantity: rules.minQuantity - 1 (0)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new empty cart is created through the API (setup.createCart())

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Add a product with quantity 0 | `POST carts/{id}` | 422; 'The quantity field must be at least 1.' |

## Expected outcome

- Zero quantities are refused

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
