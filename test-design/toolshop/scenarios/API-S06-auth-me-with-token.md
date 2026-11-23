# API-S06-auth-me-with-token

**the token opens the profile of its own customer**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@api`
- **Story:** api-auth
- **Acceptance criterion:** The token returns the profile of its own customer, without the password
- **Test data:** —

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new e2e customer is registered and logged in through the API (fixture `customer`)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Read the profile with the customer's token | `GET users/me` | 200; email, first and last name of the customer; no password field |

## Expected outcome

- A token belongs to one customer

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
