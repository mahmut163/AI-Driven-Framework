# REG-S12-name-too-long

**first and last names longer than allowed are rejected**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@registration` `@negative` `@boundary`
- **Story:** registration
- **Acceptance criterion:** Names longer than the allowed length are rejected
- **Test data:** `firstName: 41 characters (max 40)` `lastName: 21 characters (max 20)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Fill in a valid registration with a 41-character first name and a 21-character last name and press Register | `registerPage.register(buildRegistration({ firstName, lastName }))` | Server errors 'The first name field must not be greater than 40 characters.' and '... last name ... 20 characters.' |
| 3 | Check where the user is | `page URL` | Still on /auth/register; no account is created |

## Expected outcome

- Name length limits are enforced

## Cleanup

- Rejected before an account exists; nothing to clean

## Open questions

- The limits are only enforced by the server; the fields accept longer text without a maxlength. Last name allows only 20 characters, which is short for real names.
