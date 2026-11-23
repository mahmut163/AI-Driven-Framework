# CHK-S04-signed-in-greeting

**a signed-in customer is greeted by name and goes straight to the address**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@checkout`
- **Story:** checkout
- **Acceptance criterion:** A signed-in customer is greeted by name at the sign-in step and can go straight on
- **Test data:** `customer: signedInCustomer`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- Set-up through the API (not the subject of the test): a new e2e customer is registered and logged in (signedInCustomer); orders go to this account, never to a shared demo account

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Claw Hammer x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Click 'Proceed to checkout' | `proceedToSignIn()` | 'Hello e2e Reg..., you are already logged in. You can proceed to checkout.' |
| 4 | Click 'Proceed to checkout' again | `proceedToAddress()` | The billing address form is shown |

## Expected outcome

- Logged-in customers skip the sign-in

## Cleanup

- Creates an e2e customer through the API; no order
