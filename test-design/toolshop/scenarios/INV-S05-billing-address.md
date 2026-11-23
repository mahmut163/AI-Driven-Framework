# INV-S05-billing-address

**the billing address is the address of the order**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@invoices`
- **Story:** invoices
- **Acceptance criterion:** The billing address on the invoice is exactly the address of the order
- **Test data:** `address: buildAddress() + postcode lookup`

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)
- An order of this customer placed through the API (fixture placedOrder: own cart, address AT 1010, billing city/state from the postcode lookup)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the invoice's details page | `invoicesPage.openDetails(order.id)` | The invoice is shown |
| 2 | Read Billing Address | `streetField ... countryField` | Street, postal code, city, state and country as sent with the order |

## Expected outcome

- The invoice is addressed correctly

## Cleanup

- Nothing to delete: the e2e account and its orders stay on the shared demo site until it resets its data
