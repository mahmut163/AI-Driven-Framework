# API-S07-auth-me-without-token

**the profile without a token is refused with 401**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@api` `@negative` `@security`
- **Story:** api-auth
- **Acceptance criterion:** The profile needs a token
- **Test data:** —

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Read the profile without a token | `GET users/me` | 401; message 'Unauthorized' |

## Expected outcome

- Private data needs a login

## Cleanup

- None (read-only scenario).
