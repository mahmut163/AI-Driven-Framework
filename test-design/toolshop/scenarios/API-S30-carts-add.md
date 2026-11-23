# API-S30-carts-add

**an added product is in the cart with its quantity**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@api`
- **Story:** api-carts
- **Acceptance criterion:** An added product is in the cart with its quantity
- **Test data:** `product: Claw Hammer x2`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new empty cart is created through the API (setup.createCart())

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Add 2 Claw Hammers | `POST carts/{id}` | 200 |
| 2 | Read the cart | `GET carts/{id}` | One line: Claw Hammer, quantity 2 |

## Expected outcome

- Products can be added

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
