# CHK-S19-sign-in-at-checkout

**a customer who signs in at the checkout is greeted and finds the account address filled in**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@checkout`
- **Story:** checkout
- **Acceptance criterion:** A customer who signs in on the checkout's sign in tab is greeted by name and finds the account's address filled in
- **Test data:** `customer: newCustomer (address AT 1010, house number 1, Teststrasse, Vienna)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- The cart is filled through the API (seedCart: 1 x Claw Hammer)
- A new e2e customer registered through the API (fixture newCustomer), not logged in

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the cart and press Proceed | `checkoutPage.open() / proceedToSignIn()` | The Sign in step |
| 2 | Sign in on the Sign in tab | `signInHere(email, password)` | 'Hello <first> <last>, you are already logged in...' |
| 3 | Proceed to the address | `proceedToAddress()` | Country, postal code, house number, street, city and state are the account's address |

## Expected outcome

- The most common way to buy works: sign in while paying, address already there

## Cleanup

- Creates a real e2e customer account through the API on the shared demo site; the site has no account deletion and resets its data periodically

## Open questions

- Not seen on the live site before the first run (signing in is left to the tests). If the postcode lookup overwrites the saved street/city/state with its invented address, the customer's saved address is silently replaced: that would be a bug.
