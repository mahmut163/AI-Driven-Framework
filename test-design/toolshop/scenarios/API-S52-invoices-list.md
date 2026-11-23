# API-S52-invoices-list

**the customer finds the new order in their invoices**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@api` `@e2e-data`
- **Story:** api-invoices
- **Acceptance criterion:** The customer sees their orders in their invoices
- **Test data:** —

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new e2e customer is registered and logged in through the API (fixture `customer`)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Create a cart with Claw Hammer(s) and order it with cash on delivery; billing city and state from the postcode lookup | `POST invoices` | 201; an invoice |
| 2 | List the customer's invoices | `GET invoices` | 200; exactly the new invoice |
| 3 | Read it by id | `GET invoices/{id}` | 200; the same invoice number |

## Expected outcome

- Customers find their orders

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
