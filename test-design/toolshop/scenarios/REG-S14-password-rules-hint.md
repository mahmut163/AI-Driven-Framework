# REG-S14-password-rules-hint

**the password field explains the four password rules**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@registration` `@usability`
- **Story:** registration
- **Acceptance criterion:** The password field explains the four password rules
- **Test data:** `rules: messages.registration.passwordHint`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Read the hint under the password field | `registerPage.passwordHintRules` | At least 8 characters; upper and lower case letters; at least one number; at least one special symbol |

## Expected outcome

- The rules are visible before the user types

## Cleanup

- None (read-only scenario).
