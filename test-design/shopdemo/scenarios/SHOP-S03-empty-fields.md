# SHOP-S03-empty-fields

**login is blocked when the fields are empty**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@login` `@negative`
- **Story:** login
- **Acceptance criterion:** Login is blocked and a required-field warning appears when email and password are left empty
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- The local demo app is running (Playwright starts it)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the login page | `loginPage.open()` | The login form is visible |
| 2 | Leave email and password empty and press Login | `loginPage.login('', '')` | Error text 'E-posta ve şifre zorunludur' (messages.login.requiredFields); no navigation |

## Expected outcome

- Empty credentials cannot be submitted

## Cleanup

- None (read-only scenario).
