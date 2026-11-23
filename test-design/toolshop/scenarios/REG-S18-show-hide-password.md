# REG-S18-show-hide-password

**the eye button shows and hides the registration password**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@registration` `@usability`
- **Story:** registration
- **Acceptance criterion:** The eye button shows the typed password and hides it again
- **Test data:** `password: buildPassword()`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form is shown |
| 2 | Type a password | `registerPage.password.fill` | Masked (type=password) |
| 3 | Click the eye button | `passwordVisibilityToggle` | Shown as text with the typed value |
| 4 | Click it again | `passwordVisibilityToggle` | Masked again |

## Expected outcome

- The customer can check what they typed

## Cleanup

- None (read-only scenario).
