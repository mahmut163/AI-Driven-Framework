# INV-S01-list-row

**the invoice list shows each order with its number, address, date and total**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@invoices`
- **Story:** invoices
- **Acceptance criterion:** The invoice list shows each order with its number, billing street, date and total under the column headings
- **Test data:** `order: 2 x Claw Hammer = $22.96`

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)
- An order of this customer placed through the API (fixture placedOrder: own cart, address AT 1010, billing city/state from the postcode lookup)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open My invoices | `invoicesPage.open()` | Title 'Invoices'; columns Invoice Number, Billing Address, Invoice Date, Total |
| 2 | Read the only row | `invoiceRow(number)` | The invoice number, the billing street, today's date, $22.96 |

## Expected outcome

- The list identifies every order correctly

## Cleanup

- Nothing to delete: the e2e account and its orders stay on the shared demo site until it resets its data
