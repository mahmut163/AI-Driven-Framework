# shopdemo — test scenarios

**9 scenarios** (`aqd-scenario/v1`): 6 positive, 3 negative. One scenario = one automated test with the same title. The `.json` files are the source of truth; the `.md` files are generated (`npm run scenarios`).

| ID | Story | Type | Priority | Tags | What it proves |
| --- | --- | --- | --- | --- | --- |
| [SHOP-S01-valid-login](SHOP-S01-valid-login.md) | login | positive | P1 | @regression @smoke @login | valid user logs in and is redirected to the product list |
| [SHOP-S02-wrong-password](SHOP-S02-wrong-password.md) | login | negative | P1 | @regression @login @negative | an error message appears for a wrong password |
| [SHOP-S03-empty-fields](SHOP-S03-empty-fields.md) | login | negative | P2 | @regression @login @negative | login is blocked when the fields are empty |
| [SHOP-S04-account-lock](SHOP-S04-account-lock.md) | login | negative | P1 | @regression @login @negative @security | the account is locked after repeated failed attempts |
| [SHOP-S05-product-list-prices](SHOP-S05-product-list-prices.md) | purchase | positive | P2 | @regression @catalog | products are listed with their prices |
| [SHOP-S06-add-to-cart](SHOP-S06-add-to-cart.md) | purchase | positive | P1 | @regression @smoke @cart | product is added to the cart and the cart counter updates |
| [SHOP-S07-quantity-subtotal](SHOP-S07-quantity-subtotal.md) | purchase | positive | P2 | @regression @cart | subtotal updates when the quantity changes in the cart |
| [SHOP-S08-coupon-discount](SHOP-S08-coupon-discount.md) | purchase | positive | P1 | @regression @cart @pricing | INDIRIM10 coupon takes 10 percent off the subtotal |
| [SHOP-S09-place-order](SHOP-S09-place-order.md) | purchase | positive | P1 | @regression @smoke @checkout | order number and total appear after checkout |
