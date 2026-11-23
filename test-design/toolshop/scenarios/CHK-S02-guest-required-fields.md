# CHK-S02-guest-required-fields

**the guest form shows a required error for every field**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@checkout` `@negative` `@validation`
- **Story:** checkout
- **Acceptance criterion:** The guest form shows a required error for every field
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Claw Hammer x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Proceed, open 'Continue as Guest' and submit the empty form | `guestTab / guestSubmitButton` | 'Email is required', 'First name is required', 'Last name is required'; no 'Proceed' button |

## Expected outcome

- A guest must give email and name

## Cleanup

- Anonymous carts only; nothing to clean

## Open questions

- The guest first name needs at least 2 characters, but a 1-character name shows no message: only the 'required' error has a text.
