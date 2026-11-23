# API-S31-carts-same-product-twice

**adding the same product again adds up the quantity**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@api`
- **Story:** api-carts
- **Acceptance criterion:** Adding the same product again adds up in one line
- **Test data:** `product: Claw Hammer 1 + 2`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new empty cart is created through the API (setup.createCart())

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Add 1 Claw Hammer, then 2 more | `POST carts/{id}` | 200 |
| 2 | Read the cart | `GET carts/{id}` | One line with quantity 3 |

## Expected outcome

- No duplicate lines

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
