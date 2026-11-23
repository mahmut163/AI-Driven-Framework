# API-S51-invoices-order

**a customer orders a cart and gets an invoice with the right total**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@api` `@smoke` `@e2e-data`
- **Story:** api-invoices
- **Acceptance criterion:** Ordering a cart creates an invoice with the cart's total
- **Test data:** `cart: 2 x Claw Hammer (11.48)` `billing: buildAddress() + GET postcode-lookup`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new e2e customer is registered and logged in through the API (fixture `customer`)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Create a cart with Claw Hammer(s) and order it with cash on delivery; billing city and state from the postcode lookup | `POST invoices` | 201; an invoice |
| 2 | Read the invoice in the response | `-` | invoice_number like INV-2026000091; total 22.96 |

## Expected outcome

- Orders are billed correctly

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
