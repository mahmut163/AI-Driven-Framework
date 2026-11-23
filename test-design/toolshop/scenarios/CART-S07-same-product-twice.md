# CART-S07-same-product-twice

**adding the same product twice adds up in one cart line**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@cart`
- **Story:** cart
- **Acceptance criterion:** Adding the same product twice adds up in one cart line
- **Test data:** `item: Claw Hammer: 1 then 2`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the product list | `productListPage.open()` | Products are listed |
| 2 | Open Claw Hammer and add 1 to the cart (through the UI: adding is the subject) | `productDetailPage.addToCart(1)` | Header counter 1 |
| 3 | Add 2 more | `productDetailPage.addToCart(2)` | Header counter 3 |
| 4 | Open the cart | `header.openCart()` | One Claw Hammer line with quantity 3 |

## Expected outcome

- Repeated adds merge into one line

## Cleanup

- Anonymous carts only; nothing to clean
