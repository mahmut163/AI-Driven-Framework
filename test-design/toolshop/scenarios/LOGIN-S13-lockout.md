# LOGIN-S13-lockout

**three wrong passwords lock the account even for the right password**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@login` `@negative` `@security` `@boundary`
- **Story:** login
- **Acceptance criterion:** After three wrong passwords the account is locked and even the right password is refused
- **Test data:** `customer: newCustomer (registered through the API)` `attempts: rules.maxFailedLogins (3) wrong passwords`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- A shared demo account is NEVER used here: it would be locked for everyone after 3 wrong passwords

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: register a brand-new e2e customer through the API (not the subject of this test) | `newCustomer fixture -> api.registerCustomer()` | HTTP 201; the test knows the new email and password |
| 2 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 3 | Log in 3 times with the right email and a wrong password, waiting for each answer | `loginPage.attemptLogin(email, wrongPasswordFor(password)) x3` | 'Invalid email or password' after every attempt |
| 4 | Log in with the RIGHT password | `loginPage.attemptLogin(email, password)` | Error 'Account locked, too many failed attempts. Please contact the administrator.' |
| 5 | Check where the user is | `page URL` | Still on /auth/login |

## Expected outcome

- Password guessing is stopped after 3 tries

## Cleanup

- Creates a real e2e customer account through the API (e2e-reg-<time>@example.com) on the shared demo site; the site has no account deletion and resets its data periodically. The account stays locked; it is never used again

## Open questions

- The lock is permanent until an administrator unlocks it; there is no time-based unlock or email to the customer. Is that the intended policy?
- The locked message appears only for registered emails, so it reveals that an account exists (unknown emails get 'Invalid email or password' forever).
