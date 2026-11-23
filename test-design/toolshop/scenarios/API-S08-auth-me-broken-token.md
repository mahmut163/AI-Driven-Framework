# API-S08-auth-me-broken-token

**the profile with a broken token is refused with 401**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative` `@security`
- **Story:** api-auth
- **Acceptance criterion:** A forged or broken token is refused
- **Test data:** `token: brokenSessionToken`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Read the profile with a token that is not a real one | `GET users/me` | 401 |

## Expected outcome

- Only tokens the API issued are accepted

## Cleanup

- None (read-only scenario).
