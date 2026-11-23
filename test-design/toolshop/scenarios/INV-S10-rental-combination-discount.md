# INV-S10-rental-combination-discount

**a rental with a bought product shows the labelled combination discount and the rental note**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@invoices` `@discount`
- **Story:** invoices
- **Acceptance criterion:** A rental with a bought product shows the 'Discount (15%)' row and marks the rental line
- **Test data:** `order: Excavator (rental) + Claw Hammer` `expected: Discount (15%) $ 22.20, total $ 125.78`

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)
- An order of this customer placed through the API (fixture placedOrder: own cart, address AT 1010, billing city/state from the postcode lookup)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the invoice's details page | `invoicesPage.openDetails(order.id)` | The invoice is shown |
| 2 | Read the discount row and the lines | `labelOf(discountField) / lineCell(..., 'product')` | Label 'Discount (15%)', $ 22.20, total $ 125.78; the Excavator line has the rental note, the hammer line not |

## Expected outcome

- The discount is explained, not only applied

## Cleanup

- Nothing to delete: the e2e account and its orders stay on the shared demo site until it resets its data
