# API-S16-registration-too-young

**a customer younger than the minimum age is refused with 422**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@api` `@negative` `@boundary`
- **Story:** api-registration
- **Acceptance criterion:** Customers must be at least 18 years old
- **Test data:** `dob: 17 years ago`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Register a customer who is 17 | `POST users/register` | 422; dob: 'Customer must be 18 years old.' |

## Expected outcome

- Minors cannot register

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
