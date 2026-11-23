# LOGIN-S05-sql-injection

**an SQL injection in the password is refused like a wrong password**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@login` `@negative` `@security`
- **Story:** login
- **Acceptance criterion:** An SQL injection attempt in the password is refused like any wrong password
- **Test data:** `user: unknownUser.email` `password: sqlInjectionPassword (' OR '1'='1)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Log in with an unknown email and the password ' OR '1'='1 | `loginPage.attemptLogin(unknownUser.email, sqlInjectionPassword)` | Error 'Invalid email or password'; no server error, no login |
| 3 | Check where the user is | `page URL` | Still on /auth/login |

## Expected outcome

- Injection text is handled as ordinary input

## Cleanup

- None (read-only scenario).

## Open questions

- Only the password is tried: the email field refuses such text in the browser already. A real security test needs the API and a scanner; this is a smoke check.
