# E2E-S03-rental-combo-discount

**renting a machine with a bought tool gives the combination discount up to the invoice**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@e2e` `@discount`
- **Story:** e2e-journeys
- **Acceptance criterion:** A rental bought together with a tool is 15% cheaper, in the cart and on the invoice
- **Test data:** `cart: Excavator (rental, 1 hour, $136.50) + Claw Hammer ($11.48)` `rule: rules.rentalComboDiscountPercent (15)` `expected: subtotal $147.98, discount $22.20, total $125.78`

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- Clean browser: no session, empty cart (each journey runs on its own, in parallel with the others)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Register a new customer with the registration form | `registerThroughTheForm(...)` | The site sends the visitor to the login page |
| 2 | Log in with the login form | `logInThroughTheForm(...)` | The account page opens |
| 3 | Categories -> Rentals, open the Excavator and rent it | `openCategory('rentals') / openRental / rent()` | The cart counter shows 1 |
| 4 | Search and add a Claw Hammer | `openProduct / addToCart` | The cart counter shows 2 |
| 5 | Open the cart | `header.openCart()` | Subtotal $147.98, discount - $22.20, total $125.78 |
| 6 | Pay cash on delivery | `goToPaymentAs / payWith` | An invoice number |
| 7 | Open the invoice from My invoices | `openMyInvoices / openInvoice` | Subtotal $ 147.98, discount $ 22.20, total $ 125.78 |

## Expected outcome

- The discount the cart promises is the discount the customer is billed

## Cleanup

- Nothing to delete: the e2e account and its order stay on the shared demo site until it resets its data
