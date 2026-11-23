# API-S35-carts-thor-hammer

**only one Thor Hammer is allowed in a cart (400)**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-carts
- **Acceptance criterion:** A cart can hold only one Thor Hammer
- **Test data:** `product: Thor Hammer` `rule: rules.maxThorHammers (1)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new empty cart is created through the API (setup.createCart())

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Add one Thor Hammer | `POST carts/{id}` | 200 |
| 2 | Add another Thor Hammer | `POST carts/{id}` | 400; 'You can only have one Thor Hammer in the cart.' |

## Expected outcome

- The business limit is enforced by the API

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
