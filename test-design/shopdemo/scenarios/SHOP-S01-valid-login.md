# SHOP-S01-valid-login

**valid user logs in and is redirected to the product list**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@smoke` `@login`
- **Story:** login
- **Acceptance criterion:** A user who logs in with a valid email and password is redirected to the product list
- **Test data:** `user: users.standard (SHOPDEMO_USER_EMAIL / SHOPDEMO_USER_PASSWORD from .env)`

## Preconditions

- Browser has no saved session (clean context)
- The local demo app is running (Playwright starts it)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the login page | `loginPage.open()` | Email and password fields and the login button are visible |
| 2 | Enter the standard user's email and password and press Login | `loginPage.loginAs(users.standard)` | The product list page opens (URL contains /products/) |

## Expected outcome

- A valid user reaches the product list

## Cleanup

- None (read-only scenario).
