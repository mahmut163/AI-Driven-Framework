# CHK-S05-address-required

**the address step cannot continue while a required field is empty**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@checkout` `@negative` `@validation`
- **Story:** checkout
- **Acceptance criterion:** The address step cannot continue while a required address field is empty
- **Test data:** `address: buildAddress(), then street emptied`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- Set-up through the API (not the subject of the test): a new e2e customer is registered and logged in (signedInCustomer); orders go to this account, never to a shared demo account

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Claw Hammer x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Go to the address step | `goToAddressAs(signedInCustomer)` | The billing address form |
| 4 | Fill a valid address | `fillAddress(buildAddress())` | 'Proceed to checkout' is enabled |
| 5 | Clear the street | `streetInput.fill('')` | 'Proceed to checkout' is disabled |

## Expected outcome

- Every address field is mandatory

## Cleanup

- Creates an e2e customer through the API; no order

## Open questions

- The button is only disabled: no field says what is missing.
