# API-S55-invoices-wrong-city

**a city that does not belong to the postcode is refused (422)**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-invoices
- **Acceptance criterion:** The billing city must belong to the postcode
- **Test data:** `city: 'e2e-not-this-city'`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new e2e customer is registered and logged in through the API (fixture `customer`)
- A new empty cart

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Order with a city that does not match the postcode | `POST invoices` | 422; error for billing_country (address does not match) |

## Expected outcome

- Billing addresses are checked

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
