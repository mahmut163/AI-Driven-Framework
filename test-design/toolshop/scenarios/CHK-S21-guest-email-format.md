# CHK-S21-guest-email-format

**a guest email in the wrong format is refused**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@checkout` `@negative`
- **Story:** checkout
- **Acceptance criterion:** A guest email in the wrong format is refused with the email format error
- **Test data:** `email: invalidLoginEmails[0]` `guest: buildGuest() names`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- The cart is filled through the API (seedCart: 1 x Claw Hammer)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the cart and press Proceed | `checkoutPage.open() / proceedToSignIn()` | The Sign in step |
| 2 | Continue as guest with a badly formatted email | `continueAsGuest()` | 'Email format is invalid'; no Proceed button |

## Expected outcome

- No order is tied to an address that cannot be reached

## Cleanup

- None (read-only scenario).
