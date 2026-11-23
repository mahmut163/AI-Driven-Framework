# LOGIN-S14-below-lockout

**two wrong passwords do not lock the account**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@login` `@boundary` `@security`
- **Story:** login
- **Acceptance criterion:** After two wrong passwords the right password still logs the customer in
- **Test data:** `customer: newCustomer (registered through the API)` `attempts: rules.maxFailedLogins - 1 (2) wrong passwords`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- A shared demo account is NEVER used here: it would be locked for everyone after 3 wrong passwords

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: register a brand-new e2e customer through the API (not the subject of this test) | `newCustomer fixture -> api.registerCustomer()` | HTTP 201; the test knows the new email and password |
| 2 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 3 | Log in 2 times with a wrong password, waiting for each answer | `loginPage.attemptLogin(email, wrongPasswordFor(password)) x2` | 'Invalid email or password' each time |
| 4 | Log in with the right password | `loginPage.login(email, password)` | The account page (/account) opens |

## Expected outcome

- One attempt below the limit the customer can still log in; a successful login resets the count

## Cleanup

- Creates a real e2e customer account through the API (e2e-reg-<time>@example.com) on the shared demo site; the site has no account deletion and resets its data periodically
