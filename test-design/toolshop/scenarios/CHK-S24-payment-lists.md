# CHK-S24-payment-lists

**the payment list offers the five methods and buy now pay later offers 3, 6, 9 and 12 instalments**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@checkout`
- **Story:** checkout
- **Acceptance criterion:** The payment list offers exactly the five payment methods, and buy now pay later offers 3, 6, 9 and 12 instalments
- **Test data:** `methods: paymentMethodList` `instalments: instalments (3, 6, 9, 12)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- The cart is filled through the API (seedCart: 1 x Claw Hammer)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Go to the payment step | `goToPaymentAs()` | The payment form |
| 2 | Read the payment method list | `paymentMethodOptions` | Bank Transfer, Cash on Delivery, Credit Card, Buy Now Pay Later, Gift Card |
| 3 | Choose Buy Now Pay Later and read the instalment list | `instalmentOptions` | 3, 6, 9 and 12 Monthly Installments |

## Expected outcome

- Every payment option the shop offers is there, and nothing else

## Cleanup

- Creates a real e2e customer account through the API on the shared demo site; the site has no account deletion and resets its data periodically
