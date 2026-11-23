# TOOL-S07-thor-hammer-limit

**Thor Hammer cannot be added to the cart more than once**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@cart` `@negative` `@business-rule`
- **Story:** purchase
- **Acceptance criterion:** Thor Hammer cannot be added to the cart more than once and the rule message appears
- **Test data:** `product: products.thorHammer` `quantity: rules.maxThorHammers + 1 (2)`

## Preconditions

- A demo customer is logged in (session saved by setup/auth.setup.ts)
- The cart is empty

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open Thor Hammer | `productListPage.openProduct(products.thorHammer.name)` | The product detail page opens |
| 2 | Try to add 2 to the cart | `productDetailPage.addToCart(2)` | Message 'You can only have one Thor Hammer in the cart.' (messages.cart.thorHammerLimit) |
| 3 | Look at the cart counter | `productDetailPage.header.cartQuantity` | No counter: nothing was added |

## Expected outcome

- The one-Thor-Hammer rule is enforced with a message

## Cleanup

- Nothing is added; nothing to clean
