# INV-S08-payment-card-masked

**a card payment shows the card holder but never the full card number or the CVV**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@invoices` `@security` `@known-bug`
- **Story:** invoices
- **Acceptance criterion:** A card payment shows the card holder, but never the full card number or the CVV
- **Test data:** `payment: buildCreditCard() (4111-1111-1111-1111, CVV 123)`

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)
- An order of this customer placed through the API (fixture placedOrder: own cart, address AT 1010, billing city/state from the postcode lookup)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the invoice's details page | `invoicesPage.openDetails(order.id)` | The invoice is shown |
| 2 | Read Payment Information | `paymentDetail(...)` | 'Credit Card' and the holder's name; no CVV row; the card number is not shown in full |

## Expected outcome

- Card data is not exposed on the invoice

## Cleanup

- Nothing to delete: the e2e account and its orders stay on the shared demo site until it resets its data

## Open questions

- Known bug (found while mapping the invoice page): the API stores and returns the full card number, expiry and CVV (PaymentCreditCardDetails hides nothing) and the page lists every stored detail. Marked test.fail until fixed.
