# API-S04-auth-lockout

**three wrong passwords lock the account with 423, even for the right password**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@api` `@negative` `@security`
- **Story:** api-auth
- **Acceptance criterion:** Three wrong passwords in a row lock the account
- **Test data:** `rule: rules.maxFailedLogins (3)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)
- A new e2e customer is registered and logged in through the API (fixture `customer`)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Log in three times with a wrong password | `POST users/login` | 401 each time |
| 2 | Log in with the right password | `POST users/login` | 423; 'Account locked, too many failed attempts. Please contact the administrator.' |

## Expected outcome

- Brute force is stopped after three attempts

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
