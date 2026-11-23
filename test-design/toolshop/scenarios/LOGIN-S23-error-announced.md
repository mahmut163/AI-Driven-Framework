# LOGIN-S23-error-announced

**the login error is announced to screen readers**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@login` `@accessibility` `@negative`
- **Story:** login
- **Acceptance criterion:** The login error is announced to screen readers as soon as it appears
- **Test data:** `user: unknownUser (no such account; no demo account is touched)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Log in with an unknown email | `loginPage.attemptLogin(unknownUser...)` | 'Invalid email or password' |
| 3 | Check how the error is announced | `loginError aria-live` | aria-live='assertive' on the error box |

## Expected outcome

- A blind user hears why the login failed

## Cleanup

- None (read-only scenario).
