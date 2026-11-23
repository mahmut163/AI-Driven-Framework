# INV-S12-other-customers-invoice

**another customer cannot see an invoice through its address**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@invoices` `@security`
- **Story:** invoices
- **Acceptance criterion:** A customer cannot open another customer's invoice by its address
- **Test data:** `stranger: a second new e2e customer with an order`

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)
- A second e2e customer with an order of their own (placed through the API)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the stranger's invoice by its id | `invoicesPage.openDetails(strangersOrder.id)` | 'This invoice doesn't exist.'; no invoice fields, the number appears nowhere |

## Expected outcome

- Invoices are private on the screen too (API-S53 covers the API)

## Cleanup

- Nothing to delete: the e2e account and its orders stay on the shared demo site until it resets its data
