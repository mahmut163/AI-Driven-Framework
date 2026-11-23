# LOGIN-S22-email-case-insensitive

**the email address is not case sensitive**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@login` `@usability`
- **Story:** login
- **Acceptance criterion:** The email address is not case sensitive: the address typed in capitals logs the customer in
- **Test data:** `customer: newCustomer (registered through the API)` `email: newCustomer.email in capitals`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- A shared demo account is NEVER used here

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Log in with the email address in capitals and the right password | `loginPage.login(email.toUpperCase(), password)` | The account page opens with the customer's name in the menu |

## Expected outcome

- Customers are not locked out by the letter case of their address

## Cleanup

- Creates a real e2e customer account through the API (e2e-reg-<time>@example.com) on the shared demo site; the site has no account deletion and resets its data periodically
