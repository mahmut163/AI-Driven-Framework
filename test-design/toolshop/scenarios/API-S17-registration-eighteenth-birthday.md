# API-S17-registration-eighteenth-birthday

**a customer who turns 18 today can register**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@api` `@boundary` `@known-bug`
- **Story:** api-registration
- **Acceptance criterion:** A customer can register on their 18th birthday
- **Test data:** `dob: exactly 18 years ago`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Register a customer whose 18th birthday is today | `POST users/register` | 201 |

## Expected outcome

- The minimum age is inclusive

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data

## Open questions

- Known bug (REG-S15): the API answers 422 'Customer must be 18 years old.' ('before:' is strict). The test is marked test.fail until it is fixed.
