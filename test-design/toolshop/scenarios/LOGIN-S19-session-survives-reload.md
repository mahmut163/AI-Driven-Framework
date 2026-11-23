# LOGIN-S19-session-survives-reload

**the session survives a page reload**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@login` `@session`
- **Story:** login
- **Acceptance criterion:** A logged-in customer stays logged in after reloading the page
- **Test data:** `users: users.customers`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Log in with a demo account | `loginPage.loginWithAvailableAccount(users.customers)` | The account page (/account) opens |
| 3 | Reload the page | `page.reload()` | Still on /account; the user menu is shown and 'Sign in' is not |

## Expected outcome

- A reload does not log the customer out

## Cleanup

- None (read-only scenario).

## Open questions

- The session token lives in localStorage, so it also survives closing the browser and is readable by any script on the page (XSS risk). httpOnly cookies would be safer.
