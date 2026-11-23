# REG-S20-postcode-lookup-values

**the postcode lookup fills the street, city and state that the lookup API returns**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@registration` `@integration`
- **Story:** registration
- **Acceptance criterion:** The street, city and state filled in are the ones the shop's address lookup api returns
- **Test data:** `address: buildRegistration() (AT 1010, house number 1)` `oracle: api.postcodeLookup(country, postcode, house number)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The shop's postcode lookup API is reachable

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Ask the shop's lookup API for the postcode | `api.postcodeLookup(...)` | A street, city and state |
| 2 | Open the registration page | `registerPage.open()` | The registration form is shown |
| 3 | Choose the country, type postcode and house number | `registerPage.lookUpAddress()` | The form calls the lookup |
| 4 | Read street, city and state | `registerPage.street / city / state` | Exactly the values of the lookup |

## Expected outcome

- The form fills the right address, not just any text

## Cleanup

- None (read-only scenario).
