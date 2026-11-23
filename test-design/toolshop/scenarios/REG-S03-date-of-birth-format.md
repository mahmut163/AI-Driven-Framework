# REG-S03-date-of-birth-format

**a date of birth in the wrong format is rejected**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@registration` `@negative` `@validation`
- **Story:** registration
- **Acceptance criterion:** A date of birth not in YYYY-MM-DD format is rejected
- **Test data:** `dateOfBirth: invalidRegistrationValues.dateOfBirth ('15-05-1990')`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Fill in a valid registration with date of birth 15-05-1990 and press Register | `registerPage.register(buildRegistration({ dateOfBirth }))` | 'Please enter a valid date in YYYY-MM-DD format.' |
| 3 | Check where the user is | `page URL` | Still on /auth/register; no account is created |

## Expected outcome

- Only ISO dates are accepted

## Cleanup

- Rejected before an account exists; nothing to clean

## Open questions

- The field is a plain text box with a YYYY-MM-DD placeholder; a date picker would prevent the error.
