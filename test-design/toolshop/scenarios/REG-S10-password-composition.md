# REG-S10-password-composition

**a password missing an uppercase letter, a digit or a symbol is rejected**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@registration` `@negative` `@security`
- **Story:** registration
- **Acceptance criterion:** A password without an uppercase letter, a digit or a symbol is rejected
- **Test data:** `passwords: weakPasswords.noUppercase / noDigit / noSymbol (each 10 characters, one rule broken)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Fill in a valid registration | `registerPage.fill(buildRegistration())` | No errors yet |
| 3 | Use a password without an uppercase letter and press Register | `registerPage.password, submit()` | 'Password can not include invalid characters.' |
| 4 | Use a password without a digit and press Register | `registerPage.password, submit()` | 'Password can not include invalid characters.' |
| 5 | Use a password without a symbol and press Register | `registerPage.password, submit()` | 'Password can not include invalid characters.' |
| 6 | Check where the user is | `page URL` | Still on /auth/register |

## Expected outcome

- Every composition rule is enforced

## Cleanup

- Rejected before an account exists; nothing to clean

## Open questions

- The message talks about 'invalid characters' although the problem is a missing character type; the server's own messages ('must contain at least one symbol') are clearer.
