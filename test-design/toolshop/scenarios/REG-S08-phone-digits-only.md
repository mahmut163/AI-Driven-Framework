# REG-S08-phone-digits-only

**a phone number with letters is rejected**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@registration` `@negative` `@validation`
- **Story:** registration
- **Acceptance criterion:** A phone number with letters is rejected
- **Test data:** `phone: invalidRegistrationValues.phone ('abc123')`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Fill in a valid registration with phone 'abc123' and press Register | `registerPage.register(buildRegistration({ phone }))` | 'Only numbers are allowed.' under the phone field |
| 3 | Check where the user is | `page URL` | Still on /auth/register; no account is created |

## Expected outcome

- Phone accepts digits only

## Cleanup

- Rejected before an account exists; nothing to clean

## Open questions

- International numbers ('+43 ...') contain '+' and spaces and are rejected by the digits-only rule. Intended?
