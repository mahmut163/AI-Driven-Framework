# CHK-S20-wrong-password-at-checkout

**a wrong password at the checkout shows the invalid-credentials error**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@checkout` `@negative`
- **Story:** checkout
- **Acceptance criterion:** A wrong password on the sign in tab of the checkout shows the invalid email or password error
- **Test data:** `customer: newCustomer` `password: wrongPasswordFor(password), one attempt`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- The cart is filled through the API (seedCart: 1 x Claw Hammer)
- A new e2e customer registered through the API (fixture newCustomer), not logged in
- Never a demo account: 3 wrong passwords lock it for everyone

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the cart and press Proceed | `checkoutPage.open() / proceedToSignIn()` | The Sign in step |
| 2 | Sign in with a wrong password | `signInHere(email, wrong)` | 'Invalid email or password'; no Proceed button |

## Expected outcome

- A failed login at checkout says why

## Cleanup

- Creates a real e2e customer account through the API on the shared demo site; the site has no account deletion and resets its data periodically
