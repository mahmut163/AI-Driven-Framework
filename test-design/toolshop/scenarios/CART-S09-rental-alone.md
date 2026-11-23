# CART-S09-rental-alone

**a rental alone gets no discount**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@cart` `@business-rule` `@boundary`
- **Story:** cart
- **Acceptance criterion:** A rental alone gets no discount
- **Test data:** `item: Excavator x1 (rental)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Set-up: fill this browser tab's cart through the API with Excavator x1 | `seedCart([...])` | The cart exists; the header counter shows the item count |
| 2 | Open the cart (/checkout) | `checkoutPage.open()` | Step 1 'Cart' shows the cart table |
| 3 | Read the summary | `cartDiscount / cartTotal` | No discount row; total $136.50 |

## Expected outcome

- The combo discount needs both kinds of product

## Cleanup

- Anonymous carts only; nothing to clean
