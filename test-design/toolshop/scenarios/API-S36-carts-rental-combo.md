# API-S36-carts-rental-combo

**a rental together with a bought product gives the combination discount**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@api` `@discount`
- **Story:** api-carts
- **Acceptance criterion:** A rental with a bought product gives the cart a 15% discount
- **Test data:** `products: Excavator (rental) + Claw Hammer` `rule: rules.rentalComboDiscountPercent (15)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new empty cart is created through the API (setup.createCart())

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Add the Excavator and a Claw Hammer | `POST carts/{id}` | 200 each |
| 2 | Read the cart | `GET carts/{id}` | additional_discount_percentage 15 |

## Expected outcome

- The combination discount is computed by the API

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
