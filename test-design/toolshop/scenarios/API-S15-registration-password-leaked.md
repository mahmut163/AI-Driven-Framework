# API-S15-registration-password-leaked

**a password from a data leak is refused with 422**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative` `@security`
- **Story:** api-registration
- **Acceptance criterion:** A password from a public data leak is refused
- **Test data:** `password: leakedPassword ('Password1!')`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Register with a leaked password | `POST users/register` | 422; 'The given password has appeared in a data leak. Please choose a different password.' |

## Expected outcome

- Known passwords are refused

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
