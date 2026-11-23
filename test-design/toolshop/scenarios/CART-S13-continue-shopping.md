# CART-S13-continue-shopping

**continue shopping returns to the product list**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@cart` `@navigation`
- **Story:** cart
- **Acceptance criterion:** Continue shopping returns to the product list
- **Test data:** `item: Claw Hammer x1`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Claw Hammer x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Click 'Continue Shopping' | `continueShoppingButton` | The home page (product list) opens |

## Expected outcome

- Shoppers can go back without losing the cart

## Cleanup

- Anonymous carts only; nothing to clean
