# LOGIN-S12-email-spaces-ignored

**spaces around the email address are ignored**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@login` `@usability`
- **Story:** login
- **Acceptance criterion:** Spaces typed around the email address are ignored and the customer logs in
- **Test data:** `customer: newCustomer (registered through the API)` `email: '  <email>  ' (two spaces before and after)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- A shared demo account is NEVER used here: it would be locked for everyone after 3 wrong passwords

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: register a brand-new e2e customer through the API (not the subject of this test) | `newCustomer fixture -> api.registerCustomer()` | HTTP 201; the test knows the new email and password |
| 2 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 3 | Log in with the email surrounded by spaces and the right password | `loginPage.login(`  ${email}  `, password)` | The account page (/account) opens |
| 4 | Look at the user menu | `header.userMenu` | It shows the new customer's first and last name |

## Expected outcome

- A copy-pasted email with spaces still works

## Cleanup

- Creates a real e2e customer account through the API (e2e-reg-<time>@example.com) on the shared demo site; the site has no account deletion and resets its data periodically

## Open questions

- Measured 2026-11-19: the browser removes the spaces because the field is an email field (type=email); the app itself does not trim.
