# API-S53-invoices-other-customer

**another customer cannot read the invoice (404)**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@api` `@negative` `@security` `@e2e-data`
- **Story:** api-invoices
- **Acceptance criterion:** A customer cannot read another customer's invoice
- **Test data:** `stranger: a second new e2e customer`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new e2e customer is registered and logged in through the API (fixture `customer`)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Create a cart with Claw Hammer(s) and order it with cash on delivery; billing city and state from the postcode lookup | `POST invoices` | 201; an invoice |
| 2 | Register and log in a second customer | `setup` | a token |
| 3 | Read the first customer's invoice with that token | `GET invoices/{id}` | 404 |

## Expected outcome

- Invoices are private

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
