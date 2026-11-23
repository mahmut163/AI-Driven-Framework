# REG-S19-password-strength-meter

**the password strength meter rises from weak to a strong level**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@registration` `@usability` `@known-bug`
- **Story:** registration
- **Acceptance criterion:** The password strength meter rises from weak to a strong level as the password gets stronger
- **Test data:** `weak: 3 lower-case letters` `strong: buildPassword(16): every rule, twice the minimum length`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form is shown |
| 2 | Type a weak password key by key | `typePassword()` | 'Weak' is highlighted and the bar is not empty |
| 3 | Type a strong password key by key | `typePassword()` | 'Strong', 'Very Strong' or 'Excellent' is highlighted |

## Expected outcome

- The customer sees how strong the password is while typing

## Cleanup

- None (read-only scenario).

## Open questions

- Known bug (checked by real typing on 2026-11-20): the bar stays at 0% and no level is highlighted. Marked test.fail until fixed.
