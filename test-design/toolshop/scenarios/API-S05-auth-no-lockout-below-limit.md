# API-S05-auth-no-lockout-below-limit

**two wrong passwords do not lock the account**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@api` `@boundary`
- **Story:** api-auth
- **Acceptance criterion:** Fewer wrong passwords than the limit do not lock the account
- **Test data:** `rule: rules.maxFailedLogins - 1 (2)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new e2e customer is registered and logged in through the API (fixture `customer`)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Log in twice with a wrong password | `POST users/login` | 401 each time |
| 2 | Log in with the right password | `POST users/login` | 200 |

## Expected outcome

- The limit is exactly three

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
