# SHOP-S09-place-order

**order number and total appear after checkout**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@smoke` `@checkout`
- **Story:** purchase
- **Acceptance criterion:** After entering payment details and placing the order, the order number and the correct total appear
- **Test data:** `product: products.smartwatch` `payment: buildCheckoutDetails() (test card 4111 1111 1111 1111)`

## Preconditions

- Standard user is logged in (session saved by setup/auth.setup.ts)
- The cart is empty

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the smartwatch product and add 1 to the cart | `productListPage.openProduct(...), productDetailPage.addToCart(1)` | The cart counter shows 1 |
| 2 | Open the cart and proceed to checkout | `header.openCart(), cartPage.proceedToCheckout()` | The checkout form opens |
| 3 | Fill in the payment details and place the order | `checkoutPage.placeOrder(buildCheckoutDetails())` | The order confirmation page opens |
| 4 | Check the confirmation | `orderPage.orderNumber, orderPage.orderTotal` | Order number matches SD-NNNNNN (rules.orderNumberPattern); total is 2.500 TL |

## Expected outcome

- An order can be placed end to end and is confirmed with a number and the correct total

## Cleanup

- Orders live in browser storage; nothing to clean
