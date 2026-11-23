# LOGIN-S04-password-case-sensitive

**the password is case sensitive**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@login` `@negative` `@security`
- **Story:** login
- **Acceptance criterion:** A password typed with a different letter case is rejected
- **Test data:** `customer: newCustomer (registered through the API)` `password: swapCase(password) (e.g. 'Qa7!abcd' -> 'qA7!ABCD')`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- A shared demo account is NEVER used here: it would be locked for everyone after 3 wrong passwords

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: register a brand-new e2e customer through the API (not the subject of this test) | `newCustomer fixture -> api.registerCustomer()` | HTTP 201; the test knows the new email and password |
| 2 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 3 | Log in with the right email and the password with upper and lower case swapped | `loginPage.attemptLogin(email, swapCase(password))` | Error 'Invalid email or password' |
| 4 | Check where the user is | `page URL` | Still on /auth/login |

## Expected outcome

- Passwords are compared exactly, letter case included

## Cleanup

- Creates a real e2e customer account through the API (e2e-reg-<time>@example.com) on the shared demo site; the site has no account deletion and resets its data periodically
