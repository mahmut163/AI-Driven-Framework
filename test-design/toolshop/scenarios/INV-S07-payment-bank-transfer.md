# INV-S07-payment-bank-transfer

**a bank transfer shows the bank details as they were entered**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@invoices`
- **Story:** invoices
- **Acceptance criterion:** A bank transfer shows the bank name, account name and account number as entered
- **Test data:** `payment: bankTransfers.valid`

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)
- An order of this customer placed through the API (fixture placedOrder: own cart, address AT 1010, billing city/state from the postcode lookup)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the invoice's details page | `invoicesPage.openDetails(order.id)` | The invoice is shown |
| 2 | Read Payment Information | `paymentDetail('bank_name') ...` | 'Bank Transfer'; Account Name, Account Number, Bank Name (alphabetical) with the entered values |

## Expected outcome

- The customer can check how they paid

## Cleanup

- Nothing to delete: the e2e account and its orders stay on the shared demo site until it resets its data
