# LOGIN-S03-wrong-password

**a wrong password for an existing account gets the same invalid-credentials error**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@login` `@negative` `@security`
- **Story:** login
- **Acceptance criterion:** A wrong password for an existing account gets the same invalid email or password error
- **Test data:** `customer: newCustomer (registered through the API)` `password: wrongPasswordFor(password) (the real password + '-wrong')`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- A shared demo account is NEVER used here: it would be locked for everyone after 3 wrong passwords

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: register a brand-new e2e customer through the API (not the subject of this test) | `newCustomer fixture -> api.registerCustomer()` | HTTP 201; the test knows the new email and password |
| 2 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 3 | Log in with the right email and a wrong password | `loginPage.attemptLogin(email, wrongPasswordFor(password))` | Error 'Invalid email or password' (the same text as for an unknown email) |
| 4 | Check where the user is | `page URL` | Still on /auth/login |

## Expected outcome

- A wrong password is refused without saying whether the email exists

## Cleanup

- Creates a real e2e customer account through the API (e2e-reg-<time>@example.com) on the shared demo site; the site has no account deletion and resets its data periodically
