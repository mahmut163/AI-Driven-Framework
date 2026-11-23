# TOOL-S08-checkout-invoice

**cash-on-delivery order shows an invoice number**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@smoke` `@checkout`
- **Story:** purchase
- **Acceptance criterion:** After entering an address and choosing cash on delivery, the completed order shows an invoice number
- **Test data:** `product: products.clawHammer` `address: buildAddress() (Austria, 1010, house 1)` `payment: Cash on Delivery`

## Preconditions

- The saved demo session is replaced: set-up through the API registers and logs in a new e2e customer (signedInCustomer), so the order never goes to a shared demo account
- The cart is empty

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Add 1 Claw Hammer to the cart and open the cart | `productDetailPage.addToCart(), header.openCart()` | Cart counter 1; cart step shown |
| 2 | Proceed past the cart; the sign-in step greets the e2e customer by name; proceed | `checkoutPage.proceedToSignIn(), signInStep, proceedToAddress()` | 'Hello e2e Reg..., you are already logged in.'; the address step is shown |
| 3 | Enter country, postcode and house number; let the site fill street/city/state | `checkoutPage.enterAddress(buildAddress())` | Street, city and state are filled from the postcode |
| 4 | Choose Cash on Delivery, check the payment, then confirm | `checkoutPage.payWith(paymentMethods.cashOnDelivery)` | The payment success message appears, then the same button turns into 'Confirm' and places the order |
| 5 | Read the confirmation | `checkoutPage.orderConfirmation` | 'Thanks for your order!' and an invoice number like INV-2026000091 (rules.invoiceNumberPattern) |

## Expected outcome

- An order can be completed end to end and receives an invoice number

## Cleanup

- Places a real order on the test's own e2e account (the site has no order deletion); never on a demo account

## Open questions

- Overwriting the postcode-filled city makes the server reject the order (422); the test must not do that
- Changed 2026-11-19: this test used to order with the shared demo account from the saved session; orders now go to the test's own e2e account.
