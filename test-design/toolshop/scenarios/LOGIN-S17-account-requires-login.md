# LOGIN-S17-account-requires-login

**account pages send a visitor who is not logged in to the login page**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@login` `@negative` `@security`
- **Story:** login
- **Acceptance criterion:** A visitor who is not logged in is sent from the account pages to the login page
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open /account directly | `accountPage.open()` | The login page (/auth/login) opens instead |
| 2 | Open /account/favorites directly | `accountPage.openFavorites()` | The login page opens instead |

## Expected outcome

- Private pages are not shown without a session

## Cleanup

- None (read-only scenario).

## Open questions

- After logging in the customer always lands on /account, not on the page they first asked for (no return URL).
