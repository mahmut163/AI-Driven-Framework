# API-S02-auth-login-wrong-password

**a wrong password is refused with 401**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-auth
- **Acceptance criterion:** A wrong password is refused with 401 Unauthorized
- **Test data:** `password: wrongPasswordFor(customer.password)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new e2e customer is registered and logged in through the API (fixture `customer`)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Log in with a wrong password | `POST users/login` | 401; error 'Unauthorized' |

## Expected outcome

- No token for a wrong password

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
