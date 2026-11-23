# CHK-S22-address-each-field-required

**the address step stays closed while any one address field is empty**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@checkout` `@negative`
- **Story:** checkout
- **Acceptance criterion:** The address step cannot continue while any one of the typed address fields is empty
- **Test data:** `address: buildAddress()`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- The cart is filled through the API (seedCart: 1 x Claw Hammer)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Go to the address step and fill a valid address | `goToAddressAs() / fillAddress()` | Proceed is enabled |
| 2 | Empty postal code, house number, street, city and state one at a time, and fill each again | `typedAddressFields()` | Disabled while one is empty, enabled again after |

## Expected outcome

- No order with an incomplete address

## Cleanup

- Creates a real e2e customer account through the API on the shared demo site; the site has no account deletion and resets its data periodically

## Open questions

- The country cannot be emptied by a user (list without an empty choice), so it is not part of the loop.
