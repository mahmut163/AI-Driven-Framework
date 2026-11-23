# REG-S01-register-and-login

**a new customer registers and logs in with the new account**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@registration` `@smoke` `@boundary`
- **Story:** registration
- **Acceptance criterion:** A new customer who fills in every field correctly is registered and can log in with the new account
- **Test data:** `customer: buildRegistration() (unique e2e-reg-<time>@example.com, born 18 years + 1 day ago, password of exactly 8 characters)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Fill in every field (country Austria, postcode 1010, house number 1; street/city/state come from the lookup) and press Register | `registerPage.register(buildRegistration())` | The login page (/auth/login) opens |
| 3 | Log in with the new e-mail and password | `loginPage.login(email, password)` | The account page (/account) opens |
| 4 | Look at the user menu | `header.userMenu` | It shows the new customer's first and last name |

## Expected outcome

- A new customer can register and use the account right away; the youngest allowed age and the shortest allowed password are accepted

## Cleanup

- Creates a real customer account on the shared demo site (e2e-reg-<time>@example.com). The site has no account deletion; it resets its data periodically

## Open questions

- After registering, the user lands on the login page without a confirmation message. Should the page say that the account was created?
