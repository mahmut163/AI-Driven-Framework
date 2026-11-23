# INV-S14-pdf-download

**the invoice can be downloaded as a PDF once the shop has made it**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@invoices` `@slow` `@known-bug`
- **Story:** invoices
- **Acceptance criterion:** The invoice can be downloaded as a PDF once the shop has generated it
- **Test data:** `wait: rules.invoicePdfReadyMs (180 s): a job queues the PDF every minute, a worker makes it every minute, the page asks every 20 s`

## Preconditions

- practicesoftwaretesting.com and its API are reachable (precheck passed)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)
- An order of this customer placed through the API (fixture placedOrder: own cart, address AT 1010, billing city/state from the postcode lookup)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the invoice's details page | `invoicesPage.openDetails(order.id)` | The invoice is shown |
| 2 | Look at Download PDF right after the order | `downloadPdfButton` | Disabled (the PDF is not made yet) |
| 3 | Wait until the button is enabled, then download | `toBeEnabled / downloadPdf()` | A .pdf file that starts with %PDF |

## Expected outcome

- The customer gets the invoice as a document

## Cleanup

- Nothing to delete: the e2e account and its orders stay on the shared demo site until it resets its data

## Open questions

- Known bug: the PDF is queued (INITIATED within a minute) but never generated; it stayed INITIATED for over 3 minutes on 2026-11-19 and 2026-11-20 (trace: status polled every 20 s). Marked test.fail until the shop's worker processes the queue.
