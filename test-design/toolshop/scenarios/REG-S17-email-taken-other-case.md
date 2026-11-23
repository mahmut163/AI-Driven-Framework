# REG-S17-email-taken-other-case

**an already registered email typed in capitals is rejected**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@registration` `@negative` `@security`
- **Story:** registration
- **Acceptance criterion:** The email address of an existing account typed in capitals is rejected like the original
- **Test data:** `customer: newCustomer (registered through the API)` `email: newCustomer.email in capitals`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- Never a demo account's address: a second account with it would break that login for everyone

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form is shown |
| 2 | Register with the same address in capitals | `registerPage.register(buildRegistration({ email: EMAIL }))` | 'A customer with this email address already exists.'; still on /auth/register |

## Expected outcome

- One address is one account, whatever its letter case (login ignores the case: LOGIN-S22)

## Cleanup

- Creates a real e2e customer account through the API (e2e-reg-<time>@example.com) on the shared demo site; if the bug exists, a second e2e account with the capitalised address is created too. The site has no account deletion and resets its data periodically
