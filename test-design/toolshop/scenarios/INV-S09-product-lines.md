# INV-S09-product-lines

**each product line shows quantity, unit price and line total under the column headings**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@invoices`
- **Story:** invoices
- **Acceptance criterion:** Each product line shows the quantity, unit price and line total
- **Test data:** `order: 3 x Claw Hammer ($11.48) + 1 x Combination Pliers ($14.15)`

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)
- An order of this customer placed through the API (fixture placedOrder: own cart, address AT 1010, billing city/state from the postcode lookup)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the invoice's details page | `invoicesPage.openDetails(order.id)` | The invoice is shown |
| 2 | Read the Products table | `productColumnHeadings / lineCell(...)` | Columns Quantity, Product, Price, Total; hammer 3 x $11.48 = $34.44; pliers 1 x $14.15 |

## Expected outcome

- Every line is billed correctly

## Cleanup

- Nothing to delete: the e2e account and its orders stay on the shared demo site until it resets its data
