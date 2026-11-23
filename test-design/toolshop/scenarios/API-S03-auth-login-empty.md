# API-S03-auth-login-empty

**an empty login request is refused with 401**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-auth
- **Acceptance criterion:** A login request without email and password is refused
- **Test data:** `body: {}`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Send an empty login request | `POST users/login` | 401; error 'Invalid login request' |

## Expected outcome

- An empty request gets no token

## Cleanup

- None (read-only scenario).

## Open questions

- The API answers 401 for a malformed request; 422 (validation) would describe it better.
