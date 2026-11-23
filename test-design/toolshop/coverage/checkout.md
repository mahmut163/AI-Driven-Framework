# Coverage map: Checkout steps 2-4 (/checkout: Sign in, Billing Address, Payment) and the order confirmation

The cart (step 1) has its own map: `cart.md`. Status: **covered** (a test asserts it), **known bug** (a test asserts
the right behaviour and is marked `test.fail`), **not checked** (with the reason), **gap** (should be tested, no test
yet), **finding** (the site looks wrong; seen on the live site). Module tests: CHK-Sxx
(`ui-tests/toolshop/specs/checkout.spec.ts`), PUR-Sxx (`purchase.spec.ts`), E2E-S01..S03 (`e2e-journeys.spec.ts`),
API-Sxx for orders. Source of the field list: the site's `checkout/login`, `checkout/address` and
`checkout/payment` templates, plus the live API (2026-11-20). Update this file in the same change as the tests.

## Step 2: Sign in

| Field / behaviour | What is right | Covered by | Status |
|---|---|---|---|
| Visitor must choose | "Sign in" and "Continue as Guest" tabs; no way past without one | CHK-S01 | covered |
| Already logged in | "Hello <first> <last>, you are already logged in..." and Proceed | CHK-S04 | covered |
| Sign in on the Sign in tab | right email and password: greeting by name, Proceed opens the address | CHK-S19 | covered |
| Sign in tab, wrong password | "Invalid email or password", stays on the step | CHK-S20 | covered |
| Sign in tab, required / format / length errors | same rules as the login page | LOGIN-S06..S11 (login page) | not checked here: same component rules as the login page; covered there |
| Register / forgot password links | open /auth/register and /auth/forgot-password | E2E-S02 (register) | covered (register); forgot password not checked: same link as LOGIN-S16 |
| Guest form required | email, first name and last name required errors | CHK-S02 | covered |
| Guest email format | "Email format is invalid" | CHK-S21 | covered |
| Guest continue | "Continuing as guest: <first> <last> (<email>)" and Proceed | CHK-S03 | covered |
| Guest tab heading and description | the texts of the guest tab | - | not checked: low value; the confirmation text is checked |
| Two-factor (TOTP) at checkout | code step after the password | - | not checked: same reason as on the login map |

## Step 3: Billing address

| Field / behaviour | What is right | Covered by | Status |
|---|---|---|---|
| Fields | country, postal code, house number, street, city, state | CHK-S05, E2E | covered |
| Required fields | Proceed stays disabled while any field is empty | CHK-S05, CHK-S22 | covered (country: a list without an empty choice, cannot be emptied) |
| Red marking of an empty field | every empty required field is marked | - | **finding**: house number has no `is-invalid` binding in the template, so it is never marked red |
| Account address prefilled | after signing in at the checkout, the account's address is filled in | CHK-S19 | covered |
| Postcode lookup | fills street, city and state with what the lookup API returns | CHK-S23, REG-S20 | covered |
| Postcode lookup error | a postcode the API refuses (422 "The postal code format is not valid for the selected country.") shows that message in the lookup error box | CHK-S23 | covered |
| Lookup data | real addresses | - | **finding**: the lookup returns invented but repeatable addresses: AT 1010 (Vienna) gives "Mittersill, Vorarlberg", DE 10115 (Berlin) gives "Heidenheim an der Brenz, Rheinland-Pfalz". Fine for a demo stub, wrong for real customers; noted for the product owner, not asserted |

## Step 4: Payment

| Field / behaviour | What is right | Covered by | Status |
|---|---|---|---|
| Method required | nothing can be confirmed before a method is chosen | CHK-S06 | covered |
| Method list | exactly Bank Transfer, Cash on Delivery, Credit Card, Buy Now Pay Later, Gift Card | CHK-S24 | covered |
| Cash on delivery | order placed, invoice number | CHK-S03, PUR, E2E-S01 | covered |
| Bank transfer valid / invalid | order placed; one format error per field | CHK-S07, CHK-S08 | covered |
| Credit card valid / invalid | order placed; number, expiry and CVV format errors | CHK-S09, CHK-S10 | covered |
| Card holder name | required: an error, no payment | CHK-S25 | known bug (`cardHolderNotRequired`): emptied, no error and "Check payment" stays enabled |
| Card holder error text | says that the name is missing | - | **finding** to confirm: the site's text for this error is "Only letters and spaces are allowed." (source en.json), and the field has no letters-only rule; the test checks the behaviour, not the text |
| Card expiry | last month refused; this month accepted | CHK-S11, CHK-S12 | covered; this month is a known bug (`cardExpiringThisMonthRefused`) |
| Empty card fields | the server error names the missing field | CHK-S13 | known bug (`paymentErrorsUnreadable`) |
| Gift card valid / invalid | order placed; number and code format errors | CHK-S14, CHK-S15 | covered |
| Buy now pay later | instalments required; order placed with 3 | CHK-S16, CHK-S17 | covered |
| Instalment list | 3, 6, 9 and 12 monthly instalments | CHK-S24 | covered |
| Two-step button | "Check payment" first; after "Payment was successful" it becomes "Confirm" | CHK-S07..S17 (through placeOrder) | covered |
| Help texts | account number, gift card and CVV help under the fields | - | not checked: low value |

## Order confirmation and afterwards

| Behaviour | What is right | Covered by | Status |
|---|---|---|---|
| Confirmation | "Thanks for your order!" and an invoice number INV-... | CHK-S03, CHK-S07.. | covered |
| Invoice number | the same number is in My invoices | E2E-S01, E2E-S02 | covered |
| Cart afterwards | empty | CHK-S18 | covered |
| Unknown payment method (API) | refused | API (payment check) | known bug (`unknownPaymentMethodAccepted`) |

## Test data

Checkout tests use product names only (no money), so a price change on the shared site does not affect them.
PUR "cart line total is unit price times quantity" uses today's price (`liveProducts`).

## Closed from this map (2026-11-20)

CHK-S19..S25 added; the PUR line-total test uses `liveProducts`.

Findings for the product owner, not asserted: house number never marked red; the postcode lookup invents
addresses; the card holder error text does not fit the error.
