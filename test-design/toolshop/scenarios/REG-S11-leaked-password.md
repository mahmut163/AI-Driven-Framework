# REG-S11-leaked-password

**a password that appeared in a data leak is rejected**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@registration` `@negative` `@security`
- **Story:** registration
- **Acceptance criterion:** A password that appeared in a data leak is rejected
- **Test data:** `password: leakedPassword ('Password1!' - meets every rule)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Fill in a valid registration with the password 'Password1!' and press Register | `registerPage.register(buildRegistration({ password: leakedPassword }))` | Server error 'The given password has appeared in a data leak. Please choose a different password.' |
| 3 | Check where the user is | `page URL` | Still on /auth/register; no account is created |

## Expected outcome

- Known breached passwords are refused even when they meet the rules

## Cleanup

- Rejected before an account exists; nothing to clean
