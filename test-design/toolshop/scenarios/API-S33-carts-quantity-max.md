# API-S33-carts-quantity-max

**a quantity above the maximum is refused with 422**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative` `@boundary`
- **Story:** api-carts
- **Acceptance criterion:** The quantity must not be greater than 99
- **Test data:** `quantity: rules.maxQuantity + 1 (100)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new empty cart is created through the API (setup.createCart())

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Add a product with quantity 100 | `POST carts/{id}` | 422; 'The quantity field must not be greater than 99.' |

## Expected outcome

- Quantities over 99 are refused

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
