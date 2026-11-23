# API-S18-registration-maximum-age

**a customer at the maximum age is refused with 422**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative` `@boundary` `@known-bug`
- **Story:** api-registration
- **Acceptance criterion:** Customers must be younger than 75
- **Test data:** `dob: 75 years and 1 day ago`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Register a customer who is 75 | `POST users/register` | 422; dob: 'Customer must be younger than 75 years old.' |

## Expected outcome

- The maximum age is enforced

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data

## Open questions

- Known bug (REG-S05): the API accepts ages 75-92 (mutable Carbon date gives a 93-year limit). The test is marked test.fail until it is fixed.
