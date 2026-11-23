# INV-S11-eco-discount

**mostly eco-friendly products give the labelled eco discount, shown in green**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@invoices` `@discount` `@visual`
- **Story:** invoices
- **Acceptance criterion:** More than half eco-friendly items show the 'Eco-Friendly Discount (5%)' row with the amount in green
- **Test data:** `order: 2 x Safety Goggles (CO2 B) + 1 x Claw Hammer (D) = $60.00` `expected: eco discount $ 3.00, total $ 57.00, colour rgb(25, 135, 84)`

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)
- An order of this customer placed through the API (fixture placedOrder: own cart, address AT 1010, billing city/state from the postcode lookup)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the invoice's details page | `invoicesPage.openDetails(order.id)` | The invoice is shown |
| 2 | Read the eco discount row | `labelOf(ecoDiscountField) / toHaveCSS('color')` | Label 'Eco-Friendly Discount (5%)', $ 3.00 in green; total $ 57.00 |

## Expected outcome

- The eco discount is visible and marked as a saving

## Cleanup

- Nothing to delete: the e2e account and its orders stay on the shared demo site until it resets its data
