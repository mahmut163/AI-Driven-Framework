# Coverage map: Cart (/checkout, step 1)

Every field and behaviour of the cart step, and what checks it. Status: **covered** (a test asserts it), **known
bug** (a test asserts the right behaviour and is marked `test.fail`), **not checked** (with the reason), **gap**
(should be tested, no test yet), **finding** (the site looks wrong; seen on the live page). Module tests: CART-Sxx
(`ui-tests/toolshop/specs/cart.spec.ts`), with PUR-Sxx (`purchase.spec.ts`) for adding from the product page.
Source of the field list: the live page (2026-11-20). Update this file in the same change as the tests.

## Page

| Field / element | What is right | Covered by | Status |
|---|---|---|---|
| Step indicator | Cart 1, Sign in 2, Billing Address 3, Payment 4; "Cart" is the current step | CART-S16 | covered |
| Column headings | Item, Quantity, Price, Total | CART-S16 | covered |
| Header cart counter | number of items after adding from the product page | CART-S07 | covered |
| Header cart counter | follows a quantity change and a removal in the cart | CART-S19 | covered |

## Cart line

| Field | What is right | Covered by | Status |
|---|---|---|---|
| Item (product name) | every product of the cart, once | CART-S01, CART-S07 | covered |
| Quantity | the quantity put in the cart | CART-S01 | covered |
| Quantity | below 1 is corrected to 1 | CART-S03 | covered |
| Quantity | above 99 is limited to 99, with a warning | CART-S04 | covered |
| Quantity | a change updates line and cart total, with a toast | CART-S02 | covered |
| Quantity field label | a hidden label "Quantity for <product>" for screen readers | CART-S16 | covered |
| Price (unit price) | the product's price today | CART-S17 | covered |
| Total (line total) | unit price x quantity | CART-S01, CART-S02, CART-S17 | covered |
| Rental note | rentals say the price is per hour | CART-S12 | covered |
| Remove button | removes the line, with a toast | CART-S05, CART-S06 | covered |
| Remove button | reachable by keyboard and named for screen readers | CART-S18 | known bug (`cartRemoveButtonNotAccessible`): an `<a>` without `href`, text or `aria-label`; it cannot take focus, so a keyboard user cannot remove a product, and a screen reader reads nothing |

## Totals

| Row | What is right | Covered by | Status |
|---|---|---|---|
| Total | sum of the line totals | CART-S01, CART-S05 | covered |
| Subtotal and Discount (15%) | only with a rental and a bought product; amount and label | CART-S08, CART-S09 | covered |
| Eco discount (5%) | more than half eco-friendly items; exactly half gives none | CART-S10, CART-S11 | covered |
| Eco discount colour | green, like on the invoice (INV-S11) | CART-S20 | covered |

## Cart as a whole

| Behaviour | What is right | Covered by | Status |
|---|---|---|---|
| Same product added twice | one line, quantities added | CART-S07 | covered |
| Reload | the cart stays | CART-S14 | covered |
| Continue shopping | back to the product list | CART-S13 | covered |
| Empty cart | message, no checkout button | CART-S06 | covered |
| No cart at all (new visitor) | the same empty-cart message | CART-S15 | known bug (`cartPageBlankWithoutCart`) |
| Thor Hammer | only one in the cart | PUR-Sxx (purchase.spec.ts) | covered |
| Proceed to checkout | opens the Sign in step | CHK-Sxx (checkout.spec.ts) | covered |

## Test data

The cart tests take prices from the shop at run time: the `liveProducts` fixture holds `products` with today's
prices, read once per worker. Product names still come from `catalog.ts`. Purchase, E2E and invoice tests use `liveProducts`
too (2026-11-23); checkout tests use product names only.

## Closed from this map (2026-11-20)

CART-S16..S20 added. On the live site, the header counter (S19) and the green eco discount (S20) work, and the
remove button finding (S18) is confirmed.
