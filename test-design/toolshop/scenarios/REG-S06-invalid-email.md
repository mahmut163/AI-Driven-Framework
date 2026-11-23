# REG-S06-invalid-email

**an invalid email address is rejected at registration**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@registration` `@negative` `@validation`
- **Story:** registration
- **Acceptance criterion:** An invalid email address is rejected
- **Test data:** `email: invalidRegistrationValues.email ('e2e-not-an-email')`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Fill in a valid registration with an email without '@' and press Register | `registerPage.register(buildRegistration({ email }))` | 'Email format is invalid' under the email field |
| 3 | Check where the user is | `page URL` | Still on /auth/register; no account is created |

## Expected outcome

- Malformed email addresses are refused

## Cleanup

- Rejected before an account exists; nothing to clean
