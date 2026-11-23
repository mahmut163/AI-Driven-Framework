# LOGIN-S02-unregistered-email

**an unregistered email gets the invalid-credentials error**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@login` `@negative`
- **Story:** login
- **Acceptance criterion:** An unregistered email gets the invalid email or password error
- **Test data:** `user: unknownUser (no-such-user@example.com)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Log in with an email that does not exist | `loginPage.attemptLogin(unknownUser.email, unknownUser.password)` | Error 'Invalid email or password' |
| 3 | Check where the user is | `page URL` | Still on /auth/login |

## Expected outcome

- Unknown accounts are refused with a clear message

## Cleanup

- None (read-only scenario).

## Open questions

- The message is the same as for a wrong password (LOGIN-S03), so the login form does not reveal which emails are registered. Good; the registration form does reveal it (REG-S07).
