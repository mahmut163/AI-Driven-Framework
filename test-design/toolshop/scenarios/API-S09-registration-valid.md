# API-S09-registration-valid

**a valid registration creates the customer with 201**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@api` `@smoke`
- **Story:** api-registration
- **Acceptance criterion:** A complete, valid registration creates the customer
- **Test data:** `customer: buildRegistration() (unique e2e-reg-...@example.com)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Register a new customer | `POST users/register` | 201; the customer with an id, email and first name; no password field |

## Expected outcome

- New customers can register

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
