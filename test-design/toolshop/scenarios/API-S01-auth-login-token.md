# API-S01-auth-login-token

**a customer gets a bearer token for the right password**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@api` `@smoke`
- **Story:** api-auth
- **Acceptance criterion:** The right email and password return a bearer token with its lifetime
- **Test data:** `customer: fixture customer (buildRegistration())`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new e2e customer is registered and logged in through the API (fixture `customer`)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Log in with the customer's email and password | `POST users/login` | 200; access_token, token_type 'bearer', expires_in > 0 |

## Expected outcome

- A customer gets a usable token

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
