# LOGIN-S07-email-required

**an empty email alone shows only the email required error**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@login` `@negative` `@validation`
- **Story:** login
- **Acceptance criterion:** Leaving only the email empty shows only the email required error
- **Test data:** `password: unknownUser.password`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Type only a password and press Login | `loginPage.login('', password)` | 'Email is required'; no password error |

## Expected outcome

- Each field reports only its own problem

## Cleanup

- None (read-only scenario).

## Open questions

- Refused in the browser; nothing is sent to the server
