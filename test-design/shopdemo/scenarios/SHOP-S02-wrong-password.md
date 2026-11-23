# SHOP-S02-wrong-password

**an error message appears for a wrong password**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@login` `@negative`
- **Story:** login
- **Acceptance criterion:** An error message appears when the password is wrong
- **Test data:** `user: users.standard (email only)` `password: invalidPassword`

## Preconditions

- Browser has no saved session (clean context)
- The local demo app is running (Playwright starts it)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the login page | `loginPage.open()` | The login form is visible |
| 2 | Enter the standard user's email with a wrong password and press Login | `loginPage.login(users.standard.email, invalidPassword)` | Error text 'E-posta veya şifre hatalı' (messages.login.invalidCredentials); the user stays on the login page |

## Expected outcome

- Login is refused with the invalid-credentials message

## Cleanup

- None (read-only scenario).
