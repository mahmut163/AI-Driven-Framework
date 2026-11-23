# LOGIN-S11-password-length-boundaries

**passwords of exactly the minimum and maximum length reach the server**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@login` `@boundary`
- **Story:** login
- **Acceptance criterion:** Passwords of exactly 3 and 40 characters pass the length check and reach the server
- **Test data:** `lengths: rules.loginPasswordMinLength (3) and rules.loginPasswordMaxLength (40)` `user: unknownUser.email`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Log in with an unknown email and a 3-character password | `loginPage.attemptLogin(email, textOfLength(3))` | No length error; the server answers 'Invalid email or password' |
| 3 | Log in again with a 40-character password | `loginPage.attemptLogin(email, textOfLength(40))` | No length error; the server answers 'Invalid email or password' |

## Expected outcome

- The boundary lengths themselves are allowed

## Cleanup

- None (read-only scenario).

## Open questions

- An unknown email is used, so no account is affected by these attempts.
