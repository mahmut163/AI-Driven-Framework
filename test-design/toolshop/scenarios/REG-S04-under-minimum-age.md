# REG-S04-under-minimum-age

**a customer one day younger than 18 cannot register**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@registration` `@negative` `@boundary`
- **Story:** registration
- **Acceptance criterion:** A customer younger than 18 years cannot register
- **Test data:** `dateOfBirth: isoDateYearsAgo(18, -1) (turns 18 tomorrow)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Fill in a valid registration with a date of birth that makes the customer 18 tomorrow and press Register | `registerPage.register(buildRegistration({ dateOfBirth }))` | Server error 'Customer must be 18 years old.' |
| 3 | Check where the user is | `page URL` | Still on /auth/register; no account is created |

## Expected outcome

- The minimum age is enforced to the day

## Cleanup

- Rejected before an account exists; nothing to clean

## Open questions

- The form itself accepts any valid date (even 2100-01-01); only the server rejects it after submit. Should the form check the age before sending?
