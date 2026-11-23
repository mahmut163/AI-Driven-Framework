# LOGIN-S01-valid-login

**valid customer logs in and sees their name on the account page**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@login` `@smoke`
- **Story:** login
- **Acceptance criterion:** A valid customer who logs in reaches the account page and sees their name in the menu
- **Test data:** `users: users.customers (TOOLSHOP_CUSTOMER*_EMAIL/PASSWORD/NAME from .env; the next one is used when one is locked)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Log in with a demo account; if it is locked by someone else, try the next one | `loginPage.loginWithAvailableAccount(users.customers)` | The account page (/account) opens |
| 3 | Look at the user menu | `header.userMenu` | It shows the customer's name |

## Expected outcome

- A registered customer reaches their account

## Cleanup

- None (read-only scenario).

## Open questions

- Demo accounts are shared; when all are locked by other users the test cannot log in (reported as test data, not a bug).
