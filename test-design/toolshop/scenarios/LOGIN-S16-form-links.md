# LOGIN-S16-form-links

**the login form links to registration and password recovery**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@login` `@navigation`
- **Story:** login
- **Acceptance criterion:** The login form links to registration and to password recovery
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Click 'Register your account' | `loginPage.registerLink` | The registration page (/auth/register) opens |
| 3 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 4 | Click 'Forgot your Password?' | `loginPage.forgotPasswordLink` | The password recovery page (/auth/forgot-password) opens |

## Expected outcome

- A user without an account or without a password finds the way on

## Cleanup

- None (read-only scenario).
