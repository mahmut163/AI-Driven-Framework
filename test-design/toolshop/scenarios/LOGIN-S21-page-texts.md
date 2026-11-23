# LOGIN-S21-page-texts

**the login page shows its heading, field labels, button text and Google sign-in**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@login` `@ui-text`
- **Story:** login
- **Acceptance criterion:** The login page shows its heading, the field labels, the login button text and the Google sign-in button
- **Test data:** `texts: messages.login (pageTitle, emailLabel, passwordLabel, loginButton, googleButton)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Read the heading | `loginPage.heading` | 'Login' |
| 3 | Read the accessible name of each field | `emailInput / passwordInput toHaveAccessibleName` | 'Email address *' and 'Password *': each label belongs to its field |
| 4 | Read the login button and the Google button | `loginButton value / getByRole('button', {name})` | 'Login'; 'Sign in with Google' is visible |

## Expected outcome

- The visitor (and a screen reader) can tell what each field is for

## Cleanup

- None (read-only scenario).
