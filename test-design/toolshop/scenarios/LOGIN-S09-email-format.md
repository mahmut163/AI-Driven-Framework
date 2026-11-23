# LOGIN-S09-email-format

**badly formatted email addresses are rejected with a format error**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@login` `@negative` `@validation`
- **Story:** login
- **Acceptance criterion:** Badly formatted email addresses are rejected with an email format error
- **Test data:** `emails: invalidLoginEmails: 'e2e-no-at-sign', 'e2e@', '@example.com', 'e2e user@example.com'`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | For each email: type it with a valid password and press Login | `loginPage.login(email, unknownUser.password)` | 'Email format is invalid' for every one |
| 3 | Look for a server answer | `loginPage.loginError` | None: nothing was sent |

## Expected outcome

- Malformed emails never reach the server

## Cleanup

- None (read-only scenario).

## Open questions

- Refused in the browser; nothing is sent to the server
- Measured 2026-11-19: 'a@b' (no dot in the domain) is ACCEPTED as valid by the form, as in the contact form. Should a top-level domain be required?
