# LOGIN-S10-password-length-limits

**a password shorter or longer than allowed gets a length error**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@login` `@negative` `@boundary` `@validation`
- **Story:** login
- **Acceptance criterion:** A password shorter than 3 or longer than 40 characters gets a length error
- **Test data:** `lengths: rules.loginPasswordMinLength - 1 (2) and rules.loginPasswordMaxLength + 1 (41)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Type a valid email and a 2-character password, press Login | `loginPage.login(email, textOfLength(2))` | 'Password length is invalid' |
| 3 | Type a 41-character password, press Login | `loginPage.login(email, textOfLength(41))` | 'Password length is invalid' |
| 4 | Look for a server answer | `loginPage.loginError` | None: nothing was sent |

## Expected outcome

- Passwords outside 3..40 characters are refused in the browser

## Cleanup

- None (read-only scenario).

## Open questions

- Refused in the browser; nothing is sent to the server
- The login form allows 3..40 characters, but registration requires at least 8. A 3-character password can never be right; should login use the same minimum?
- The message does not say the allowed length; registration names it.
