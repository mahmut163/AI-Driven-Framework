# INV-S04-general-information

**general information shows the number, date and total, and no subtotal or discount rows without a discount**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@invoices`
- **Story:** invoices
- **Acceptance criterion:** General information shows the invoice number, date and total; subtotal and discount rows only appear with a discount
- **Test data:** `order: 2 x Claw Hammer = $22.96, no discount`

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)
- An order of this customer placed through the API (fixture placedOrder: own cart, address AT 1010, billing city/state from the postcode lookup)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the invoice's details page | `invoicesPage.openDetails(order.id)` | The invoice is shown |
| 2 | Read General Information | `invoiceNumberField / invoiceDateField / subtotalField / totalField` | The order's number and date; total $ 22.96 |
| 3 | Look for subtotal and discount rows | `subtotalField / discountField / ecoDiscountField` | None is shown (the subtotal would only repeat the total) |

## Expected outcome

- The amounts are right and nothing misleading is shown

## Cleanup

- Nothing to delete: the e2e account and its orders stay on the shared demo site until it resets its data
