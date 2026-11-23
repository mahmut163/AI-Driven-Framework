# E2E-S02-guest-becomes-customer

**a visitor fills the cart, creates an account at checkout, orders and finds the order after signing in again**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@e2e`
- **Story:** e2e-journeys
- **Acceptance criterion:** A visitor can decide to create an account at checkout without losing the cart, and finds the order later
- **Test data:** `cart: Claw Hammer + Combination Pliers = $25.63` `payment: Cash on Delivery`

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- Clean browser: no session, empty cart (each journey runs on its own, in parallel with the others)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Without an account, add a Claw Hammer and Combination Pliers | `openProduct / addToCart` | Cart total $25.63 |
| 2 | At the sign-in step, follow 'Register your account' | `checkoutPage.goToRegistration()` | The registration page opens |
| 3 | Register, then log in | `registerPage.register / logInThroughTheForm` | The account page opens |
| 4 | Open the cart | `header.openCart()` | Both products still there, total $25.63 |
| 5 | Order with cash on delivery | `goToPaymentAs / payWith` | An invoice number |
| 6 | Sign out, log in again, open My invoices | `signOut / logInThroughTheForm / openMyInvoices` | Exactly one invoice: this number, $25.63 |

## Expected outcome

- Nothing is lost on the way from visitor to customer, and the order stays with the account

## Cleanup

- Nothing to delete: the e2e account and its order stay on the shared demo site until it resets its data
