# API-S54-invoices-empty-order

**an order without billing address, payment or cart names every missing field (422)**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-invoices
- **Acceptance criterion:** An order needs a payment, a billing address and a cart
- **Test data:** `body: {}`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new e2e customer is registered and logged in through the API (fixture `customer`)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Order with an empty body | `POST invoices` | 422; errors for payment_method, payment_details, billing_street, billing_city, billing_country, cart_id |

## Expected outcome

- Incomplete orders are refused

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
