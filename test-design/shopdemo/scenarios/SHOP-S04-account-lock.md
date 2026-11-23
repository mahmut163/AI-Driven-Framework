# SHOP-S04-account-lock

**the account is locked after repeated failed attempts**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@login` `@negative` `@security`
- **Story:** login
- **Acceptance criterion:** After 5 failed attempts the account is locked and a lock warning appears
- **Test data:** `user: users.standard (email only)` `password: invalidPassword` `attempts: rules.maxLoginAttempts (5)`

## Preconditions

- Browser has no saved session (clean context)
- The local demo app is running (Playwright starts it)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the login page | `loginPage.open()` | The login form is visible |
| 2 | Try to log in with a wrong password 5 times in a row | `loginPage.login(users.standard.email, invalidPassword) x5` | Each attempt is refused |
| 3 | Check the page after the 5th attempt | `loginPage.lockWarning` | The lock warning 'Hesabınız kilitlendi' is visible |

## Expected outcome

- After the allowed number of failed attempts the account is locked and the user is told so

## Cleanup

- The demo app keeps the attempt counter in page memory; reloading the page unlocks it

## Open questions

- Does the lock survive a page reload, and does it expire? Not specified in the story (the demo app forgets it on reload).
