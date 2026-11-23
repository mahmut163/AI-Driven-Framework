# INV-S06-payment-cash-on-delivery

**cash on delivery shows the payment method and no payment details**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@invoices`
- **Story:** invoices
- **Acceptance criterion:** Cash on delivery shows only the payment method
- **Test data:** `payment: cash-on-delivery`

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)
- An order of this customer placed through the API (fixture placedOrder: own cart, address AT 1010, billing city/state from the postcode lookup)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the invoice's details page | `invoicesPage.openDetails(order.id)` | The invoice is shown |
| 2 | Read Payment Information | `paymentMethodField / paymentDetailLabels` | 'Cash on Delivery', no detail rows |

## Expected outcome

- No empty or invented payment details

## Cleanup

- Nothing to delete: the e2e account and its orders stay on the shared demo site until it resets its data
