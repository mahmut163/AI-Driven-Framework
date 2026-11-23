# E2E-S01-full-customer-journey

**a new customer finds products, edits the cart, pays by card and finds the invoice**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@e2e`
- **Story:** e2e-journeys
- **Acceptance criterion:** A new customer can find products, change the cart, pay and get the invoice of exactly that order
- **Test data:** `customer: buildRegistration() (new e2e-reg-...@example.com)` `cart: Combination Pliers x1 + Claw Hammer x2 + Safety Goggles x1; then hammers -> 3, goggles removed = $48.59` `payment: buildCreditCard() (expiry next month)`

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- Clean browser: no session, empty cart (each journey runs on its own, in parallel with the others)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Register a new customer with the registration form | `registerThroughTheForm(...)` | The site sends the visitor to the login page |
| 2 | Log in with the login form | `logInThroughTheForm(...)` | The account page opens |
| 3 | Filter the product list by the Pliers category and sort by price, high to low | `toggleFilter / sortBy` | Only pliers, prices descending |
| 4 | Open Combination Pliers from the list and add it | `product(...).click() / addToCart()` | Name and price $14.15 on the page; 'Product added to shopping cart.' |
| 5 | Search and add 2 Claw Hammers, then 1 Safety Goggles | `openProduct / addToCart` | The cart counter shows 4 |
| 6 | In the cart, change the hammers to 3 and remove the goggles | `setQuantity / remove` | Lines: Combination Pliers, Claw Hammer; hammer line $34.44; total $48.59 |
| 7 | Go through sign-in, address and pay by credit card | `goToPaymentAs / fillCreditCard / placeOrder` | 'Thanks for your order!' with an invoice number |
| 8 | Open My invoices and the invoice | `openMyInvoices / openInvoice` | Same number, total $ 48.59, Credit Card, 2 lines (hammer x 3), a Download PDF button |
| 9 | Read the customer's invoices from the API | `GET invoices (api.invoicesOf)` | Exactly this invoice with total 48.59 |

## Expected outcome

- The main way through the shop works from the first page to the stored invoice

## Cleanup

- Nothing to delete: the e2e account and its order stay on the shared demo site until it resets its data
