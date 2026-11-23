# LOGIN-S20-sign-out

**signing out ends the session and the account pages ask for login again**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@login` `@session` `@security`
- **Story:** login
- **Acceptance criterion:** Signing out ends the session and the account pages ask for login again
- **Test data:** `users: users.customers`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Log in with a demo account | `loginPage.loginWithAvailableAccount(users.customers)` | The account page (/account) opens |
| 3 | Open the user menu and click 'Sign out' | `header.signOut()` | The page reloads; the 'Sign in' link is shown |
| 4 | Open /account directly | `accountPage.open()` | The login page (/auth/login) opens |

## Expected outcome

- After signing out the account is not reachable from this browser

## Cleanup

- None (read-only scenario).

## Open questions

- Sign out only deletes the token in the browser; the server is not told (source: header logout() calls tokenStorage.signOut()). A copied token stays valid until it expires. Should sign out invalidate it on the server?
