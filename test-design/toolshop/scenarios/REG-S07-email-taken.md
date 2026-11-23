# REG-S07-email-taken

**an email address that is already registered is rejected**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@registration` `@negative`
- **Story:** registration
- **Acceptance criterion:** An email address that is already registered is rejected
- **Test data:** `email: existingCustomerEmail (a public demo account)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Fill in a valid registration with the e-mail of an existing customer and press Register | `registerPage.register(buildRegistration({ email: existingCustomerEmail }))` | Server error 'A customer with this email address already exists.' |
| 3 | Check where the user is | `page URL` | Still on /auth/register; no account is created |

## Expected outcome

- The same e-mail cannot own two accounts

## Cleanup

- Rejected before an account exists; nothing to clean

## Open questions

- The message confirms that an e-mail address has an account (account enumeration). Acceptable for this shop?
