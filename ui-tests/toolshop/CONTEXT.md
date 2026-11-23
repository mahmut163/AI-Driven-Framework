# Toolshop (practicesoftwaretesting.com) — project context for the test generator

A realistic hardware store published for test automation practice (Angular + REST API, version 5).
Test id attribute: `data-test`. Price format: `$11.48` (on the product detail page the unit price shows as `11.48`, without `$`).
Environments: `prod` (practicesoftwaretesting.com) and `with-bugs` (a version with deliberate bugs).

## Session

- There is NO shared login session (settings: shared_session false): tests run in parallel and every test that needs a
  login brings its own account (`signedInCustomer`, `newCustomer`). Shared demo accounts appear only in the login tests.
  Such a spec only calls `await productListPage.open();` in `test.beforeEach`.
- Login tests must start without a session: `test.use(anonymous);` inside the describe.
- Failed-login tests use `unknownUser`, or the `newCustomer` fixture when the email must exist (wrong password,
  lockout): the site locks an account after 3 failures, so shared demo accounts are never tried with a wrong password.
- `newCustomer` is registered through the API (set-up only); the login itself is always typed into the form.
- Cart and checkout tests fill the cart through the API (`seedCart([{ product, quantity }])`, then
  `checkoutPage.open()`); adding to the cart is tested through the UI only where adding is the subject.
- Orders are placed only by `signedInCustomer` (an e2e account logged in through the API) or a `buildGuest()` guest,
  never by a demo account. `checkoutPage.goToPaymentAs(signedInCustomer, buildAddress())` checks the greeting first. Demo accounts may be locked by others; logging in always
  goes through `loginWithAvailableAccount(users.customers)`.

## Fixtures and page objects

- `loginPage`: `open()`, `login(email, password)`, `loginAs(user)`, `loginWithAvailableAccount(users.customers)` (skips
  locked accounts, returns the account used), `emailError`, `passwordError`, `loginError`, `header`
- `productListPage`: `open()`, `productCards`, `product(name)`, `productNames`, `productPrices`, `search(term)`,
  `searchResultCount`, `searchResults`, `openProduct(name)` (searches and opens the detail page), `header`
  Catalog: `sortBy(label)`, `toggleFilter(label)`, `goToNextPage()`, `goToPage(n)`, `searchAndWait(term)`,
  `clearSearch()`, `raiseMaxPriceToLimit()`, `listedNames()`, `listedPrices()` (each waits for the reloaded list);
  order checks use `isAscending` / `isDescending` from `../support/order` inside `expect.poll`.
- `productDetailPage`: `productName`, `unitPrice`, `quantityInput`, `addToCart(quantity?)`, `toast.message`, `header`
- `checkoutPage` (single page, 4 steps): `productTitles`, `cartLine(productName)`, `cartTotal`, `proceedToSignIn()`,
  `proceedToAddress()`, `enterAddress(address)`, `payWith(method)`, `paymentSuccessMessage`, `orderConfirmation`
  (the invoice number is inside this text: `rules.invoiceNumberPattern`), `header`
- `header` (component, on every page): `userMenu` (name of the logged-in user), `signInLink`, `cartLink`,
  `cartQuantity`, `openCart()`

## Data and helpers (paths relative to the spec file)

- `../fixtures`: `test`, `expect`, `anonymous`; data fixtures `newCustomer` (a `Registration`: `email`, `password`,
  `firstName`, `lastName`, ...) and `api` (`ToolshopApi`: `registerCustomer`, `loginToken`)
- `../data/users`: `users.customers` (demo accounts: `email`, `password`, `name`), `unknownUser` (`email`, `password`)
- `../data/catalog`: `products.clawHammer | thorHammer` (`name`, `price`), `searchTerms.clawHammer`
- `../data/checkout`: `buildAddress(overrides?)`, `paymentMethods.cashOnDelivery | bankTransfer`
- `../data/rules`: `rules.maxThorHammers`, `rules.invoiceNumberPattern`
- `../data/messages`: `messages.login.invalidCredentials | emailRequired | passwordRequired`,
  `messages.cart.productAdded | thorHammerLimit`, `messages.checkout.orderThanks`
- `../support/money`: `formatPrice(amount)`, `lineTotal(unitPrice, quantity)`

## Rules

- The home page is paginated: use `openProduct(name)` to reach a product (it searches first).
- Product card ids may differ per environment; products are found by name, ids never go into tests.
- The site is shared: a test only touches data it created; never change a demo account's profile or password.
- Add `{ tag: '@smoke' }` to critical-path tests: successful login, add to cart, order completion.
- The describe block always carries `{ tag: '@regression' }`.
