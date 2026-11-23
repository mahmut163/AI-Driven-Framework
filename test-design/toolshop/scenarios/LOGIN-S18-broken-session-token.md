# LOGIN-S18-broken-session-token

**a broken session token does not open the account page**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@login` `@negative` `@security`
- **Story:** login
- **Acceptance criterion:** A broken session token does not open the account page
- **Test data:** `token: brokenSessionToken ('e2e-not-a-real-token') written into the site's localStorage`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The home page is shown |
| 2 | Store an invalid session token in the browser | `plantSessionToken(page, brokenSessionToken)` | The token is stored under the site's session key |
| 3 | Open /account | `accountPage.open()` | The account page is NOT shown; the 'Sign in' link is visible |

## Expected outcome

- A tampered or corrupted token gives no access

## Cleanup

- None (read-only scenario).

## Open questions

- Measured 2026-11-19: the visitor is sent to the HOME page, not to the login page as without a token (LOGIN-S17), and the invalid token stays in storage. Should the app remove it and show the login page?
