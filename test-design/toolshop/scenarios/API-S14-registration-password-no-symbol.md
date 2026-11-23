# API-S14-registration-password-no-symbol

**a password without a symbol is refused with 422**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-registration
- **Acceptance criterion:** The password must contain a symbol
- **Test data:** `password: weakPasswords.noSymbol`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Register with a password without a symbol | `POST users/register` | 422; an error for password |

## Expected outcome

- Weak passwords are refused

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
