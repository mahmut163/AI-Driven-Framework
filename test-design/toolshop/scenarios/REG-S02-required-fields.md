# REG-S02-required-fields

**the empty registration form shows a required error for every field**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@registration` `@negative` `@validation`
- **Story:** registration
- **Acceptance criterion:** Submitting the empty form shows a required error for every field
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Press Register without filling anything | `registerPage.submit()` | A required error under each of the 12 fields: First name, Last name, Date of Birth, Country, Postcode, House number, Street, City, State, Phone, Email, Password |
| 3 | Check where the user is | `page URL` | Still on /auth/register |

## Expected outcome

- Every field is mandatory and named in its error

## Cleanup

- None (read-only scenario).

## Open questions

- The password field shows three messages at once when empty ('Password is required', 'minimal 6 characters', 'invalid characters'); only the first applies.
