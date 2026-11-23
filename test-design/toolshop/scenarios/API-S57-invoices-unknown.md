# API-S57-invoices-unknown

**an unknown invoice answers 404**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-invoices
- **Acceptance criterion:** An unknown invoice answers 404
- **Test data:** `id: an id that does not exist`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new e2e customer is registered and logged in through the API (fixture `customer`)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Read an invoice id that does not exist | `GET invoices/{id}` | 404; 'Requested item not found' |

## Expected outcome

- Missing invoices are reported clearly

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
