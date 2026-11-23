# LOGIN-S08-password-required

**an empty password alone shows only the password required error**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@login` `@negative` `@validation`
- **Story:** login
- **Acceptance criterion:** Leaving only the password empty shows only the password required error
- **Test data:** `email: unknownUser.email`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Type only an email and press Login | `loginPage.login(email, '')` | 'Password is required'; no email error |

## Expected outcome

- Each field reports only its own problem

## Cleanup

- None (read-only scenario).

## Open questions

- Refused in the browser; nothing is sent to the server
