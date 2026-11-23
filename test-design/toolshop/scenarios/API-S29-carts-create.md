# API-S29-carts-create

**a new cart is created empty with 201**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@api` `@smoke`
- **Story:** api-carts
- **Acceptance criterion:** A new cart is created empty
- **Test data:** —

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Create a cart | `POST carts` | 201; an id |
| 2 | Read the cart | `GET carts/{id}` | 200; no items |

## Expected outcome

- Carts can be created

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
