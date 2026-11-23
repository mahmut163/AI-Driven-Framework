# REG-S09-password-too-short

**a password one character shorter than the minimum is rejected**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@registration` `@negative` `@boundary` `@security` `@known-bug`
- **Story:** registration
- **Acceptance criterion:** A password one character shorter than the minimum is rejected
- **Test data:** `password: buildPassword(7) (meets every other rule)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Fill in a valid registration with a 7-character password that meets every other rule and press Register | `registerPage.register(buildRegistration({ password: buildPassword(7) }))` | Password error 'Password must be minimal 8 characters long.' (the real minimum) |
| 3 | Check where the user is | `page URL` | Still on /auth/register; no account is created |

## Expected outcome

- Passwords shorter than 8 characters are refused

## Cleanup

- Rejected before an account exists; nothing to clean

## Open questions

- KNOWN BUG (2026-11-20): the site answers 'minimal 6 characters' while the hint and the server require 8. The test expects the message to name 8 and is marked test.fail until fixed.
