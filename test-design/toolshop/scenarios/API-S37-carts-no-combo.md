# API-S37-carts-no-combo

**a cart with only bought products gets no combination discount**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@discount`
- **Story:** api-carts
- **Acceptance criterion:** Bought products alone get no combination discount
- **Test data:** `product: Claw Hammer`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new empty cart is created through the API (setup.createCart())

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Add a Claw Hammer | `POST carts/{id}` | 200 |
| 2 | Read the cart | `GET carts/{id}` | additional_discount_percentage is null |

## Expected outcome

- No discount without a rental

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
