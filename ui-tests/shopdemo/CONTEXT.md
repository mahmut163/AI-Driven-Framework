# ShopDemo — project context for the test generator

Local demo shop (a Turkish store: its UI text is Turkish). Test id attribute: `data-testid`. Price format: `2.160 TL`.

## Session
- Tests that need a login start with the session saved by `setup/auth.setup.ts`; they do not log in again.
  Such a spec only calls `await productListPage.open();` in `test.beforeEach`.
- Login tests must start without a session: `test.use(anonymous);` inside the describe.

## Fixtures and page objects
- `loginPage`: `open()`, `login(email, password)`, `loginAs(user)`, `errorMessage`, `lockWarning`
- `productListPage`: `open()`, `productCards`, `card(productName)`, `openProduct(productName)`, `header`
- `productDetailPage`: `addToCart(quantity)`, `addedToast`, `header`
- `cartPage`: `open()`, `items`, `setQuantity(row, quantity)`, `applyCoupon(code)`, `subtotal`, `discount`, `total`, `proceedToCheckout()`, `header`
- `checkoutPage`: `placeOrder(details)`, `header`
- `orderPage`: `orderNumber`, `orderTotal`, `header`
- `header` (component, on every shop page): `cartCount`, `openCart()`

## Data and helpers (paths relative to the spec file)
- `../fixtures`: `test`, `expect`, `anonymous`
- `../data/users`: `users.standard` (`email`, `password`), `invalidPassword`
- `../data/catalog`: `products.headphones | smartwatch | powerbank` (`id`, `name`, `price`), `coupons.welcome10` (`code`, `rate`)
- `../data/checkout`: `buildCheckoutDetails(overrides?)`
- `../data/rules`: `rules.maxLoginAttempts`, `rules.orderNumberPattern`
- `../data/messages`: `messages.login.requiredFields`, `messages.login.invalidCredentials`
- `../support/money`: `formatPrice(amount)`, `percentOf(amount, rate)`
- `../support/cart-state`: `seedCart(page, [{ product, quantity }])` — prepares the cart without clicking through the UI

## Rules
- Tests that do not test add-to-cart behaviour (coupon, quantity) prepare the cart with `seedCart`.
- Add `{ tag: '@smoke' }` to critical-path tests: successful login, add to cart, end-to-end order.
- The describe block always carries `{ tag: '@regression' }`.
- Test titles are English; expected UI text comes from `../data/messages` (Turkish, as the app shows it).
