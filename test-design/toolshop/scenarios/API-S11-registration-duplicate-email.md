# API-S11-registration-duplicate-email

**an email that is already registered is refused with 409 Conflict**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-registration
- **Acceptance criterion:** An email can be registered only once
- **Test data:** `email: the fixture customer's email`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new e2e customer is registered and logged in through the API (fixture `customer`)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Register again with the same email | `POST users/register` | 409; email: 'A customer with this email address already exists.' |

## Expected outcome

- No duplicate accounts

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data

## Open questions

- By design (BaseFormRequest): when the only problem is a duplicate, the API answers 409 Conflict instead of 422.
