# CHK-S23-postcode-lookup-at-checkout

**the postcode lookup at the checkout fills what the lookup API returns and explains a refused postcode**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@checkout` `@integration`
- **Story:** checkout
- **Acceptance criterion:** The postcode lookup at the checkout fills the values the lookup api returns and shows the message for a refused postcode
- **Test data:** `address: buildAddress() (AT 1010, 1)` `oracle: api.postcodeLookup(...)` `refused: postcodeOfWrongFormat '99999' (5 digits for Austria)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- The cart is filled through the API (seedCart: 1 x Claw Hammer)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Ask the lookup API for the postcode | `api.postcodeLookup` | A street, city and state |
| 2 | Go to the address step and type country, postcode and house number | `fillAddress()` | Street, city and state are the lookup's values |
| 3 | Type a 5-digit Austrian postcode | `postalCodeInput.fill` | The lookup error box shows 'The postal code format is not valid for the selected country.' |

## Expected outcome

- The customer gets the right address, or is told why not

## Cleanup

- Creates a real e2e customer account through the API on the shared demo site; the site has no account deletion and resets its data periodically

## Open questions

- The lookup error box text is taken from the API's 422 answer (checked 2026-11-20); its display on the page is seen in the first run.
