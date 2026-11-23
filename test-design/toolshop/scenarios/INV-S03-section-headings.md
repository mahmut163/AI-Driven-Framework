# INV-S03-section-headings

**the invoice details are grouped under their four section headings**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@invoices`
- **Story:** invoices
- **Acceptance criterion:** The details page groups the invoice under General Information, Billing Address, Payment Information and Products
- **Test data:** —

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)
- An order of this customer placed through the API (fixture placedOrder: own cart, address AT 1010, billing city/state from the postcode lookup)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the invoice's details page | `invoicesPage.openDetails(order.id)` | The invoice is shown |
| 2 | Read the section headings | `sectionHeadings` | General Information, Billing Address, Payment Information, Products |

## Expected outcome

- The page structure is complete

## Cleanup

- Nothing to delete: the e2e account and its orders stay on the shared demo site until it resets its data
