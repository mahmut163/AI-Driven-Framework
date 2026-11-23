# Coverage map: My invoices (/account/invoices) and invoice details (/account/invoices/<id>)

Every field the customer sees, and what checks it. Status: **covered** (a test asserts it), **not checked** (with the reason). Module tests: INV-Sxx
(`ui-tests/toolshop/specs/invoices.spec.ts`). Source of the field list: the site's
`account/invoices` templates. Update this file in the same change as the tests.

## Invoice list

| Field / element | What is right | Covered by | Status |
|---|---|---|---|
| Page title "Invoices" | the heading is shown | INV-S01 | covered |
| Column headings | Invoice Number, Billing Address, Invoice Date, Total | INV-S01 | covered |
| Row: invoice number | the number from the order confirmation | E2E-S01, E2E-S02 | covered |
| Row: billing address | the street of the order | INV-S01 | covered |
| Row: invoice date | the order date (today) | INV-S01 | covered |
| Row: total | `$48.59` format, equals the order total | E2E-S01, E2E-S02 | covered |
| One row per order, own orders only | count = number of own orders | E2E-S02 (1 row) | covered |
| New customer without orders | empty list, no error | INV-S02 | covered |
| "Details" opens the invoice | the details page of that invoice | E2E-S01, E2E-S03 | covered |

## Invoice details: General information

| Field | What is right | Covered by | Status |
|---|---|---|---|
| Section heading | "General Information" | INV-S03 | covered |
| Invoice number | equals the confirmation | E2E-S01 | covered |
| Invoice date | today, in the site's date format | INV-S04 | covered |
| Subtotal | only with a discount (otherwise it would repeat the total); sum of the lines, `$ 0.00` format | E2E-S03, INV-S04 (absent), INV-S11 | covered |
| Discount (15%) row | only with a rental + bought product; label shows the percentage | E2E-S03, INV-S10 | covered |
| Discount row absent | no discount -> no row | INV-S04 | covered |
| Eco-Friendly Discount (5%) row | only when > half the items are CO2 A/B; amount in green | INV-S11 | covered |
| Total | subtotal - discounts | E2E-S01, E2E-S03 | covered |

## Invoice details: Billing address

| Field | What is right | Covered by | Status |
|---|---|---|---|
| Section heading | "Billing Address" | INV-S03 | covered |
| Street, Postal code, City, State, Country | exactly the address of the order | INV-S05 | covered |

## Invoice details: Payment information

| Field | What is right | Covered by | Status |
|---|---|---|---|
| Section heading | "Payment Information" | INV-S03 | covered |
| Payment method | the method chosen ("Credit Card", ...) | E2E-S01, INV-S06, INV-S07, INV-S08 | covered |
| Cash on delivery | no detail rows | INV-S06 | covered |
| Bank transfer details | bank name, account name, account number as entered; listed in alphabetical order of the keys (Account Name, Account Number, Bank Name), not in the order of the payment form | INV-S07 | covered |
| Credit card details | **card number masked, no CVV** (only the holder and the last digits) | INV-S08 | covered as **known bug** (`test.fail`): the API stores and returns the full card number and CVV |

## Invoice details: Products

| Field | What is right | Covered by | Status |
|---|---|---|---|
| Section heading + column headings | Products; Quantity, Product, Price, Total | INV-S09 | covered |
| Line quantity and product name | as ordered | E2E-S01, INV-S09 | covered |
| Line unit price | the product price, `$14.15` | INV-S09 | covered |
| Line total | price x quantity | INV-S09 | covered |
| Discounted line | old price struck through, offer price shown | INV-S11 | covered |
| Rental line | marked as rental | INV-S10 | covered |

## Invoice details: actions and access

| Element | What is right | Covered by | Status |
|---|---|---|---|
| Download PDF | disabled right after the order, enabled once generated (a background job, up to ~2.5 min); the file is a PDF | INV-S14 (E2E-S01 checks the button is there) | covered as **known bug**: the PDF is queued but never generated |
| Another customer's invoice by URL | not shown ("not exist" message), no data | API-S53, INV-S12 | covered |
| Invoice page without login | redirect to the login page | INV-S13 | covered |

## Colours (only where the colour carries meaning)

| Element | What is right | Status |
|---|---|---|
| Eco discount amount | green (`text-success`, rgb(25, 135, 84)) | covered INV-S11 |
| Discounted line price | struck through (`.discounted`) | not checked: see Discounted line |
| Other colours, fonts, layout | - | not checked: no meaning of their own, and screenshot comparisons on a public site with changing data are flaky; revisit with visual tests and masks if needed |
