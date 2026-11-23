# LOGIN-S06-required-fields

**email and password required errors when the fields are empty**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@login` `@negative` `@validation`
- **Story:** login
- **Acceptance criterion:** Leaving both fields empty shows the email and password required errors
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Press Login without typing anything | `loginPage.login('', '')` | 'Email is required' and 'Password is required' |
| 3 | Check where the user is | `page URL` | Still on /auth/login |

## Expected outcome

- Both fields are mandatory

## Cleanup

- None (read-only scenario).

## Open questions

- Refused in the browser; nothing is sent to the server
