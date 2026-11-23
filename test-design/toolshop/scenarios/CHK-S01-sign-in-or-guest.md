# CHK-S01-sign-in-or-guest

**a visitor must sign in or continue as guest before the address step**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@checkout` `@negative` `@security`
- **Story:** checkout
- **Acceptance criterion:** A visitor who is not logged in must sign in or continue as guest at the sign-in step
- **Test data:** `item: Claw Hammer x1`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Claw Hammer x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Click 'Proceed to checkout' | `proceedToSignIn()` | Tabs 'Sign in' and 'Continue as Guest'; no 'Proceed' button to the address |

## Expected outcome

- An anonymous visitor cannot reach the address step

## Cleanup

- Anonymous carts only; nothing to clean

## Open questions

- The sign-in form here allows passwords of 6..40 characters, the login page 3..40 and registration requires 8: three different rules for one password.
