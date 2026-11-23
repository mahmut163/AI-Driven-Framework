# INV-S02-list-empty

**a customer without orders sees an empty invoice list**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@invoices` `@negative`
- **Story:** invoices
- **Acceptance criterion:** A customer without orders sees an empty list, not an error
- **Test data:** —

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open My invoices | `invoicesPage.open()` | Title 'Invoices', logged in as the customer, no rows |

## Expected outcome

- No orders is a normal state

## Cleanup

- Nothing to delete: the e2e account and its orders stay on the shared demo site until it resets its data
