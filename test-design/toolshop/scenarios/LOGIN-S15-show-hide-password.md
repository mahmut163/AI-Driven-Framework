# LOGIN-S15-show-hide-password

**the eye button shows and hides the password**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@login` `@usability`
- **Story:** login
- **Acceptance criterion:** The eye button shows the typed password and hides it again
- **Test data:** `password: unknownUser.password`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and click 'Sign in' | `loginPage.open()` | The login form is visible |
| 2 | Type a password | `loginPage.passwordInput.fill(password)` | The characters are hidden (type=password) |
| 3 | Click the eye button | `loginPage.passwordVisibilityToggle` | The password is readable (type=text) and unchanged |
| 4 | Click the eye button again | `loginPage.passwordVisibilityToggle` | The characters are hidden again |

## Expected outcome

- Users can check what they typed

## Cleanup

- None (read-only scenario).

## Open questions

- Accessibility: the eye button has no text, aria-label or title, so screen readers announce just 'button' (measured 2026-11-19). It also has no data-test id.
