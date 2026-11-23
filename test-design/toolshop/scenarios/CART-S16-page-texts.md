# CART-S16-page-texts

**the cart shows the checkout steps, the column headings and a label for each quantity**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@cart` `@ui-text` `@accessibility`
- **Story:** cart
- **Acceptance criterion:** The cart shows the step indicator with Cart as the current step, the column headings and a label for each quantity
- **Test data:** `cart: 1 x Claw Hammer`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- The cart is filled through the API (seedCart); prices are today's prices from the API (liveProducts)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the cart | `checkoutPage.open()` | The cart step is shown |
| 2 | Read the step indicator | `stepLabels / currentStepLabel` | Cart, Sign in, Billing Address, Payment; Cart is current |
| 3 | Read the column headings | `cartColumnHeadings` | Item, Quantity, Price, Total, (empty) |
| 4 | Read the quantity field's accessible name | `quantityOf(name)` | 'Quantity for Claw Hammer' |

## Expected outcome

- The customer knows where they are and what each column means

## Cleanup

- Nothing to delete: an anonymous cart without an order
