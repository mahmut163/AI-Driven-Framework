"""Test templates for practicesoftwaretesting.com (Toolshop).

Good test examples on a realistic site:
  - Expected values are computed from test data (line total = unit price x quantity).
  - Products are found by name, not id; the home page is paginated, so we search first.
  - A shared demo account is never tried with a wrong password (the site locks it after 3); failed-login tests
    use a non-existent account or an e2e account the test registers itself (through the API: set-up, not subject).
  - Demo accounts can be locked by others: login uses the next unlocked account.
"""
from qa_agents.agents.generator.spec_builder import Template, TargetTemplates

TEMPLATES = TargetTemplates(
    templates=(
        # ---- Login (anonymous). The login itself is ALWAYS done through the form; accounts the test needs of its own
        #      (wrong passwords, lockout) are registered through the API first (newCustomer fixture) ----
        Template(("step indicator",), "the cart shows the checkout steps, the column headings and a label for each quantity", """\
const hammer = liveProducts.clawHammer;
await seedCart([{ product: hammer, quantity: 1 }]);
await checkoutPage.open();
await expect(checkoutPage.stepLabels).toHaveText(messages.checkout.steps);
await expect(checkoutPage.currentStepLabel).toHaveText(messages.checkout.steps[0]);
await expect(checkoutPage.cartColumnHeadings).toHaveText(messages.cart.columns);
await expect(checkoutPage.quantityOf(hammer.name)).toHaveAccessibleName(messages.cart.quantityLabel(hammer.name));""", story="cart"),
        Template(("unit price, and the line total",), "each cart line shows the unit price and the line total is unit price times quantity", """\
const hammers = { product: liveProducts.clawHammer, quantity: 3 };
const goggles = { product: liveProducts.safetyGoggles, quantity: 2 };
await seedCart([hammers, goggles]);
await checkoutPage.open();
for (const { product, quantity } of [hammers, goggles]) {
  await expect(checkoutPage.unitPriceOf(product.name)).toHaveText(formatPrice(product.price));
  await expect(checkoutPage.linePriceOf(product.name)).toHaveText(formatPrice(lineTotal(product.price, quantity)));
}""", story="cart"),
        Template(("by keyboard",), "the remove button can be reached by keyboard and has a name", """\
test.fail(true, knownBugs.cartRemoveButtonNotAccessible);
const hammer = liveProducts.clawHammer;
await seedCart([{ product: hammer, quantity: 1 }]);
await checkoutPage.open();
// Tab from the quantity field: the next stop in the line must be its remove button.
await checkoutPage.quantityOf(hammer.name).focus();
await page.keyboard.press('Tab');
await expect(checkoutPage.removeButtonOf(hammer.name)).toBeFocused();
await expect(checkoutPage.removeButtonOf(hammer.name)).toHaveAccessibleName(/\\S/);
await page.keyboard.press('Enter');
await expect(checkoutPage.cartLine(hammer.name)).toHaveCount(0);""", story="cart"),
        Template(("header counter",), "the header cart counter follows quantity changes and removals in the cart", """\
const hammer = liveProducts.clawHammer;
const goggles = liveProducts.safetyGoggles;
await seedCart([
  { product: hammer, quantity: 1 },
  { product: goggles, quantity: 2 },
]);
await checkoutPage.open();
await expect(checkoutPage.header.cartQuantity).toHaveText('3');
await checkoutPage.setQuantity(hammer.name, 3);
await expect(checkoutPage.header.cartQuantity).toHaveText('5');
await checkoutPage.remove(goggles.name);
await expect(checkoutPage.header.cartQuantity).toHaveText('3');""", story="cart"),
        Template(("in green",), "the eco discount in the cart is shown in green", """\
await seedCart([
  { product: liveProducts.safetyGoggles, quantity: 2 },
  { product: liveProducts.clawHammer, quantity: 1 },
]);
await checkoutPage.open();
await expect(checkoutPage.cartEcoDiscount).toBeVisible();
// Green marks a saving, the same colour as on the invoice (INV-S11).
await expect(checkoutPage.cartEcoDiscount).toHaveCSS('color', rules.successColor);""", story="cart"),
        Template(("finds the account",), "a customer who signs in at the checkout is greeted and finds the account address filled in", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.proceedToSignIn();
await checkoutPage.signInHere(newCustomer.email, newCustomer.password);
await expect(checkoutPage.signInStep).toContainText(
  messages.checkout.signedIn(newCustomer.firstName, newCustomer.lastName),
);
await checkoutPage.proceedToAddress();
// The address the account was registered with (through the API) is the one the customer sees.
await expect(checkoutPage.countrySelect).toHaveValue(newCustomer.countryCode);
await expect(checkoutPage.postalCodeInput).toHaveValue(newCustomer.postalCode);
await expect(checkoutPage.houseNumberInput).toHaveValue(newCustomer.houseNumber);
await expect(checkoutPage.streetInput).toHaveValue(newCustomer.street);
await expect(checkoutPage.cityInput).toHaveValue(newCustomer.city);
await expect(checkoutPage.stateInput).toHaveValue(newCustomer.state);""", story="checkout"),
        Template(("wrong password on the sign in",), "a wrong password at the checkout shows the invalid-credentials error", """\
// Our own e2e account, one wrong attempt: nothing is locked.
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.proceedToSignIn();
await checkoutPage.signInHere(newCustomer.email, wrongPasswordFor(newCustomer.password));
await expect(checkoutPage.signInError).toHaveText(messages.login.invalidCredentials);
await expect(checkoutPage.proceedFromSignInButton).toBeHidden();""", story="checkout"),
        Template(("guest email",), "a guest email in the wrong format is refused", """\
const guest = buildGuest();
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.proceedToSignIn();
await checkoutPage.continueAsGuest({ ...guest, email: invalidLoginEmails[0] });
await expect(checkoutPage.guestEmailError).toHaveText(messages.checkout.guestEmailInvalid);
await expect(checkoutPage.proceedAsGuestButton).toBeHidden();""", story="checkout"),
        Template(("any one of",), "the address step stays closed while any one address field is empty", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToAddressAs(signedInCustomer);
await checkoutPage.fillAddress(buildAddress());
await expect(checkoutPage.proceedFromAddressButton).toBeEnabled();
for (const [name, field] of checkoutPage.typedAddressFields()) {
  const value = await field.inputValue();
  await field.fill('');
  await expect(checkoutPage.proceedFromAddressButton, `${name} empty`).toBeDisabled();
  await field.fill(value);
  await expect(checkoutPage.proceedFromAddressButton, `${name} filled again`).toBeEnabled();
}""", story="checkout"),
        Template(("lookup at the checkout",), "the postcode lookup at the checkout fills what the lookup API returns and explains a refused postcode", """\
const address = buildAddress();
// Oracle: the shop's own lookup for the same postcode and house number.
const expected = await api.postcodeLookup(address.countryCode, address.postalCode, address.houseNumber);
expect(expected.street, 'the lookup knows this postcode').toBeTruthy();
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToAddressAs(signedInCustomer);
await checkoutPage.fillAddress(address);
await expect(checkoutPage.streetInput).toHaveValue(expected.street!);
await expect(checkoutPage.cityInput).toHaveValue(expected.city!);
await expect(checkoutPage.stateInput).toHaveValue(expected.state!);
await checkoutPage.postalCodeInput.fill(postcodeOfWrongFormat);
await expect(checkoutPage.postcodeLookupError).toContainText(messages.checkout.postcodeWrongFormat);""", story="checkout"),
        Template(("five payment methods",), "the payment list offers the five methods and buy now pay later offers 3, 6, 9 and 12 instalments", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await expect(checkoutPage.paymentMethodOptions).toHaveText(paymentMethodList);
await checkoutPage.choosePayment(paymentMethods.buyNowPayLater);
await expect(checkoutPage.instalmentOptions).toHaveText(Object.values(instalments));""", story="checkout"),
        Template(("card holder",), "a card payment cannot go on without the card holder name", """\
test.fail(true, knownBugs.cardHolderNotRequired);
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await checkoutPage.choosePayment(paymentMethods.creditCard);
await checkoutPage.fillCreditCard(buildCreditCard());
await expect(checkoutPage.finishButton).toBeEnabled();
await checkoutPage.cardHolderInput.fill('');
await checkoutPage.cardHolderInput.blur();
await expect(checkoutPage.paymentFieldErrors).toHaveCount(1);
await expect(checkoutPage.finishButton).toBeDisabled();""", story="checkout"),
        Template(("co₂ rating a to e",), "sorting by CO2 rating orders the ratings both ways, and the sort list has its six options", """\
await productListPage.open();
await expect(productListPage.sortOptions).toHaveText(Object.values(messages.catalog.sort));
for (const [label, sort] of [
  [messages.catalog.sort.co2Ascending, 'co2_rating,asc'],
  [messages.catalog.sort.co2Descending, 'co2_rating,desc'],
] as const) {
  // Oracle: the ratings of the first page as the shop sorts them (ties may come in any order, ratings may not).
  const expected = (await api.listing({ sort })).slice(0, rules.productsPerPage).map((p) => p.co2Rating);
  await productListPage.sortBy(label);
  await expect.poll(() => productListPage.listedCo2Ratings(), label).toEqual(expected);
}""", story="catalog"),
        Template(("highlights the rating",), "every product card highlights the CO2 rating the shop holds for it", """\
const ratings = new Map((await api.listing()).map((p) => [p.name, p.co2Rating]));
await productListPage.open();
for (const name of await productListPage.listedNames()) {
  await expect(productListPage.co2RatingOf(name), name).toHaveText(ratings.get(name)!);
}""", story="catalog"),
        Template(("page number",), "a page number opens that page and the arrows stop at the first and the last page", """\
const listed = await api.listing();
const lastPage = Math.ceil(listed.length / rules.productsPerPage);
await productListPage.open();
await expect(productListPage.pageNumberButtons).toHaveCount(lastPage);
await expect(productListPage.currentPage).toHaveText('1');
// On the first page the back arrow is switched off (its list item is 'disabled' and takes the click).
await expect(productListPage.previousPageItem).toHaveClass(/\\bdisabled\\b/);
await productListPage.goToPage(lastPage);
await expect(productListPage.currentPage).toHaveText(String(lastPage));
await expect(productListPage.productCards).toHaveCount(listed.length - (lastPage - 1) * rules.productsPerPage);
// On the last page the next arrow is switched off.
await expect(productListPage.nextPageItem).toHaveClass(/\\bdisabled\\b/);""", story="catalog"),
        Template(("category and a brand",), "a category and a brand together show only products of both", """\
// A brand that has products in the category today (visitors of the shared site change both).
const category = catalog.pliersCategory.label;
const [{ brand }] = await api.listing({ category });
const expected = await api.listing({ category, brand });
await productListPage.open();
await productListPage.toggleFilter(category);
await productListPage.toggleFilter(brand);
await expect(productListPage.productNames).toHaveText(expected.slice(0, rules.productsPerPage).map((p) => p.name));""", story="catalog"),
        Template(("minimum price",), "raising the minimum price hides the cheaper products and shows the new minimum", """\
await productListPage.open();
const minimum = await productListPage.raiseMinPrice();
expect(minimum).toBeGreaterThan(1);
await expect(productListPage.minPriceLabel).toHaveText(String(minimum));
await productListPage.sortBy(messages.catalog.sort.priceLowToHigh);
const [cheapest] = await api.listing({ minPrice: minimum, sort: 'price,asc' });
await expect(productListPage.productNames.first()).toHaveText(cheapest.name);
expect(Math.min(...(await productListPage.listedPrices()))).toBeGreaterThanOrEqual(minimum);""", story="catalog"),
        Template(("price handles",), "the price range handles are named for screen readers", """\
test.fail(true, knownBugs.priceHandlesUnnamed);
await productListPage.open();
await expect(productListPage.minPriceHandle).toHaveAccessibleName(/price/i);
await expect(productListPage.maxPriceHandle).toHaveAccessibleName(/price/i);""", story="catalog"),
        Template(("unregistered",), "an unregistered email gets the invalid-credentials error", """\
await loginPage.open();
await loginPage.attemptLogin(unknownUser.email, unknownUser.password);
await expect(loginPage.loginError).toHaveText(messages.login.invalidCredentials);
await expect(page).toHaveURL(routes.login);""", story="login"),
        Template(("wrong password for an existing",), "a wrong password for an existing account gets the same invalid-credentials error", """\
await loginPage.open();
await loginPage.attemptLogin(newCustomer.email, wrongPasswordFor(newCustomer.password));
await expect(loginPage.loginError).toHaveText(messages.login.invalidCredentials);
await expect(page).toHaveURL(routes.login);""", story="login"),
        Template(("letter case",), "the password is case sensitive", """\
await loginPage.open();
await loginPage.attemptLogin(newCustomer.email, swapCase(newCustomer.password));
await expect(loginPage.loginError).toHaveText(messages.login.invalidCredentials);
await expect(page).toHaveURL(routes.login);""", story="login"),
        Template(("sql injection",), "an SQL injection in the password is refused like a wrong password", """\
await loginPage.open();
await loginPage.attemptLogin(unknownUser.email, sqlInjectionPassword);
await expect(loginPage.loginError).toHaveText(messages.login.invalidCredentials);
await expect(page).toHaveURL(routes.login);""", story="login"),
        Template(("both fields empty",), "email and password required errors when the fields are empty", """\
await loginPage.open();
await loginPage.login('', '');
await expect(loginPage.emailError).toHaveText(messages.login.emailRequired);
await expect(loginPage.passwordError).toHaveText(messages.login.passwordRequired);
await expect(page).toHaveURL(routes.login);""", story="login"),
        Template(("only the email empty",), "an empty email alone shows only the email required error", """\
await loginPage.open();
await loginPage.login('', unknownUser.password);
await expect(loginPage.emailError).toHaveText(messages.login.emailRequired);
await expect(loginPage.passwordError).toBeHidden();""", story="login"),
        Template(("only the password empty",), "an empty password alone shows only the password required error", """\
await loginPage.open();
await loginPage.login(unknownUser.email, '');
await expect(loginPage.passwordError).toHaveText(messages.login.passwordRequired);
await expect(loginPage.emailError).toBeHidden();""", story="login"),
        Template(("badly formatted",), "badly formatted email addresses are rejected with a format error", """\
await loginPage.open();
for (const email of invalidLoginEmails) {
  await loginPage.login(email, unknownUser.password);
  await expect(loginPage.emailError, email).toHaveText(messages.login.emailInvalid);
}
await expect(loginPage.loginError).toBeHidden();""", story="login"),
        Template(("shorter than 3",), "a password shorter or longer than allowed gets a length error", """\
await loginPage.open();
for (const length of [rules.loginPasswordMinLength - 1, rules.loginPasswordMaxLength + 1]) {
  await loginPage.login(unknownUser.email, textOfLength(length, 'e2e'));
  await expect(loginPage.passwordError, `${length} characters`).toHaveText(messages.login.passwordLength);
}
await expect(loginPage.loginError).toBeHidden();""", story="login"),
        Template(("exactly 3 and 40",), "passwords of exactly the minimum and maximum length reach the server", """\
await loginPage.open();
for (const length of [rules.loginPasswordMinLength, rules.loginPasswordMaxLength]) {
  await loginPage.attemptLogin(unknownUser.email, textOfLength(length, 'e2e'));
  await expect(loginPage.passwordError, `${length} characters`).toBeHidden();
  await expect(loginPage.loginError, `${length} characters`).toHaveText(messages.login.invalidCredentials);
}""", story="login"),
        Template(("spaces typed around",), "spaces around the email address are ignored", """\
await loginPage.open();
await loginPage.login(`  ${newCustomer.email}  `, newCustomer.password);
await expect(page).toHaveURL(routes.account);
await expect(loginPage.header.userMenu).toContainText(`${newCustomer.firstName} ${newCustomer.lastName}`);""", story="login"),
        Template(("three wrong passwords",), "three wrong passwords lock the account even for the right password", """\
await loginPage.open();
for (let attempt = 1; attempt <= rules.maxFailedLogins; attempt++) {
  await loginPage.attemptLogin(newCustomer.email, wrongPasswordFor(newCustomer.password));
  await expect(loginPage.loginError, `attempt ${attempt}`).toHaveText(messages.login.invalidCredentials);
}
await loginPage.attemptLogin(newCustomer.email, newCustomer.password);
await expect(loginPage.loginError).toHaveText(messages.login.accountLocked);
await expect(page).toHaveURL(routes.login);""", story="login"),
        Template(("two wrong passwords",), "two wrong passwords do not lock the account", """\
await loginPage.open();
for (let attempt = 1; attempt < rules.maxFailedLogins; attempt++) {
  await loginPage.attemptLogin(newCustomer.email, wrongPasswordFor(newCustomer.password));
}
await loginPage.login(newCustomer.email, newCustomer.password);
await expect(page).toHaveURL(routes.account);""", story="login"),
        Template(("eye button",), "the eye button shows and hides the password", """\
await loginPage.open();
await loginPage.passwordInput.fill(unknownUser.password);
await expect(loginPage.passwordInput).toHaveAttribute('type', 'password');
await loginPage.passwordVisibilityToggle.click();
await expect(loginPage.passwordInput).toHaveAttribute('type', 'text');
await expect(loginPage.passwordInput).toHaveValue(unknownUser.password);
await loginPage.passwordVisibilityToggle.click();
await expect(loginPage.passwordInput).toHaveAttribute('type', 'password');""", story="login"),
        Template(("field labels",), "the login page shows its heading, field labels, button text and Google sign-in", """\
await loginPage.open();
await expect(loginPage.heading).toHaveText(messages.login.pageTitle);
// The accessible name comes from the field's own label: proves the label belongs to the field.
await expect(loginPage.emailInput).toHaveAccessibleName(new RegExp(`^${messages.login.emailLabel}`));
await expect(loginPage.passwordInput).toHaveAccessibleName(new RegExp(`^${messages.login.passwordLabel}`));
await expect(loginPage.loginButton).toHaveValue(messages.login.loginButton);
await expect(page.getByRole('button', { name: messages.login.googleButton })).toBeVisible();""", story="login"),
        Template(("not case sensitive",), "the email address is not case sensitive", """\
await loginPage.open();
await loginPage.login(newCustomer.email.toUpperCase(), newCustomer.password);
await expect(page).toHaveURL(routes.account);
await expect(loginPage.header.userMenu).toContainText(`${newCustomer.firstName} ${newCustomer.lastName}`);""", story="login"),
        Template(("screen readers",), "the login error is announced to screen readers", """\
await loginPage.open();
await loginPage.attemptLogin(unknownUser.email, unknownUser.password);
await expect(loginPage.loginError).toHaveText(messages.login.invalidCredentials);
// "assertive": a screen reader reads the error at once, without the user searching the page for it.
await expect(loginPage.loginError).toHaveAttribute('aria-live', 'assertive');""", story="login"),
        Template(("password recovery",), "the login form links to registration and password recovery", """\
await loginPage.open();
await loginPage.registerLink.click();
await expect(page).toHaveURL(routes.register);
await loginPage.open();
await loginPage.forgotPasswordLink.click();
await expect(page).toHaveURL(routes.forgotPassword);""", story="login"),
        Template(("not logged in",), "account pages send a visitor who is not logged in to the login page", """\
await accountPage.open();
await expect(page).toHaveURL(routes.login);
await accountPage.openFavorites();
await expect(page).toHaveURL(routes.login);""", story="login"),
        Template(("broken session token",), "a broken session token does not open the account page", """\
await productListPage.open();
await plantSessionToken(page, brokenSessionToken);
await accountPage.open();
await expect(page).not.toHaveURL(routes.account);
await expect(accountPage.header.signInLink).toBeVisible();""", story="login"),
        Template(("reloading",), "the session survives a page reload", """\
await expect(page).toHaveURL(routes.account);
await page.reload();
await expect(page).toHaveURL(routes.account);
await expect(loginPage.header.userMenu).toBeVisible();
await expect(loginPage.header.signInLink).toBeHidden();""", needs_session=True, story="login"),
        Template(("signing out",), "signing out ends the session and the account pages ask for login again", """\
await loginPage.header.signOut();
await expect(loginPage.header.signInLink).toBeVisible();
await accountPage.open();
await expect(page).toHaveURL(routes.login);""", needs_session=True, story="login"),
        Template(("valid customer",), "valid customer logs in and sees their name on the account page", """\
const user = await loginPage.loginWithAvailableAccount(users.customers);
await expect(page).toHaveURL(/\\/account/);
await expect(loginPage.header.userMenu).toContainText(user.name);""", smoke=True, story="login"),
        Template(("thor",), "Thor Hammer cannot be added to the cart more than once", """\
await productListPage.openProduct(products.thorHammer.name);
await productDetailPage.addToCart(rules.maxThorHammers + 1);
await expect(productDetailPage.toast.message).toHaveText(messages.cart.thorHammerLimit);
await expect(productDetailPage.header.cartQuantity).toBeHidden();""", needs_session=True, story="purchase"),
        Template(("search",), "search lists only matching products with their prices", """\
const term = searchTerms.clawHammer;
await productListPage.search(term);
const names = productListPage.resultNames();
await expect(names.first()).toBeVisible();
for (const name of await names.allTextContents()) {
  expect(name).toContain(term);
}
await expect(productListPage.product(liveProducts.clawHammer.name)).toContainText(
  formatPrice(liveProducts.clawHammer.price),
);""",
                 needs_session=True, story="purchase"),
        Template(("line total",), "cart line total is unit price times quantity", """\
const quantity = 3;
// Today's price from the shop: visitors of the shared site edit products.
const expectedTotal = formatPrice(lineTotal(liveProducts.clawHammer.price, quantity));
await productListPage.openProduct(products.clawHammer.name);
await productDetailPage.addToCart(quantity);
await expect(productDetailPage.header.cartQuantity).toHaveText(String(quantity));
await productDetailPage.header.openCart();
await expect(checkoutPage.cartLine(products.clawHammer.name)).toContainText(expectedTotal);
await expect(checkoutPage.cartTotal).toHaveText(expectedTotal);""", needs_session=True, story="purchase"),
        Template(("notification",), "adding to the cart shows a notification and updates the counter", """\
const quantity = 2;
await productListPage.openProduct(products.clawHammer.name);
await productDetailPage.addToCart(quantity);
await expect(productDetailPage.toast.message).toHaveText(messages.cart.productAdded);
await expect(productDetailPage.header.cartQuantity).toHaveText(String(quantity));""", needs_session=True, smoke=True, story="purchase"),
        Template(("invoice",), "cash-on-delivery order shows an invoice number", """\
await productListPage.openProduct(products.clawHammer.name);
await productDetailPage.addToCart();
await expect(productDetailPage.header.cartQuantity).toHaveText('1');
await productDetailPage.header.openCart();
await checkoutPage.proceedToSignIn();
await expect(checkoutPage.signInStep).toContainText(messages.checkout.signedIn(signedInCustomer.firstName, signedInCustomer.lastName));
await checkoutPage.proceedToAddress();
await checkoutPage.enterAddress(buildAddress());
await checkoutPage.payWith(paymentMethods.cashOnDelivery);
await expect(checkoutPage.orderConfirmation).toContainText(messages.checkout.orderThanks);
await expect(checkoutPage.orderConfirmation).toContainText(rules.invoiceNumberPattern);""", needs_session=True, smoke=True, story="purchase"),
        # ---- Cart (anonymous; the cart is filled through the API, the cart page itself is tested) -------------
        Template(("lists every product",), "the cart lists every product with its price, quantity and line total", """\
const hammers = { product: liveProducts.clawHammer, quantity: 2 };
const pliers = { product: liveProducts.combinationPliers, quantity: 1 };
await seedCart([hammers, pliers]);
await checkoutPage.open();
await expect(checkoutPage.productTitles).toContainText([hammers.product.name, pliers.product.name]);
await expect(checkoutPage.quantityOf(hammers.product.name)).toHaveValue(String(hammers.quantity));
await expect(checkoutPage.quantityOf(pliers.product.name)).toHaveValue(String(pliers.quantity));
const hammersTotal = lineTotal(hammers.product.price, hammers.quantity);
const pliersTotal = lineTotal(pliers.product.price, pliers.quantity);
await expect(checkoutPage.linePriceOf(hammers.product.name)).toHaveText(formatPrice(hammersTotal));
await expect(checkoutPage.linePriceOf(pliers.product.name)).toHaveText(formatPrice(pliersTotal));
await expect(checkoutPage.cartTotal).toHaveText(formatPrice(roundCents(hammersTotal + pliersTotal)));""", story="cart"),
        Template(("changing a quantity",), "changing a quantity updates the line total and the cart total", """\
const hammer = liveProducts.clawHammer;
const newQuantity = 3;
await seedCart([{ product: hammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.setQuantity(hammer.name, newQuantity);
await expect(checkoutPage.toast.withText(messages.cart.quantityUpdated)).toBeVisible();
await expect(checkoutPage.linePriceOf(hammer.name)).toHaveText(formatPrice(lineTotal(hammer.price, newQuantity)));
await expect(checkoutPage.cartTotal).toHaveText(formatPrice(lineTotal(hammer.price, newQuantity)));""", story="cart"),
        Template(("below 1",), "a quantity below the minimum is corrected to the minimum", """\
const hammer = liveProducts.clawHammer;
await seedCart([{ product: hammer, quantity: 2 }]);
await checkoutPage.open();
await checkoutPage.setQuantity(hammer.name, rules.minQuantity - 1);
await expect(checkoutPage.quantityOf(hammer.name)).toHaveValue(String(rules.minQuantity));
await expect(checkoutPage.linePriceOf(hammer.name)).toHaveText(formatPrice(lineTotal(hammer.price, rules.minQuantity)));""", story="cart"),
        Template(("above 99",), "a quantity above the maximum is limited to the maximum with a warning", """\
const pliers = liveProducts.slipJointPliers;
await seedCart([{ product: pliers, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.setQuantity(pliers.name, rules.maxQuantity + 1);
await expect(checkoutPage.toast.withText(messages.cart.maxQuantity)).toBeVisible();
await expect(checkoutPage.quantityOf(pliers.name)).toHaveValue(String(rules.maxQuantity));
await expect(checkoutPage.linePriceOf(pliers.name)).toHaveText(formatPrice(lineTotal(pliers.price, rules.maxQuantity)));""", story="cart"),
        Template(("removing a product",), "removing a product updates the cart total", """\
const hammer = liveProducts.clawHammer;
const pliers = liveProducts.combinationPliers;
await seedCart([{ product: hammer, quantity: 1 }, { product: pliers, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.remove(hammer.name);
await expect(checkoutPage.toast.withText(messages.cart.productDeleted)).toBeVisible();
await expect(checkoutPage.cartLine(hammer.name)).toHaveCount(0);
await expect(checkoutPage.cartTotal).toHaveText(formatPrice(pliers.price));""", story="cart"),
        Template(("last product",), "removing the last product leaves an empty cart", """\
await seedCart([{ product: liveProducts.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.remove(liveProducts.clawHammer.name);
await expect(checkoutPage.emptyCartMessage).toHaveText(messages.cart.empty);
await expect(checkoutPage.proceedFromCartButton).toBeHidden();""", story="cart"),
        Template(("same product twice",), "adding the same product twice adds up in one cart line", """\
const hammer = liveProducts.clawHammer;
await productListPage.open();
await productListPage.openProduct(hammer.name);
await productDetailPage.addToCart(1);
await expect(productDetailPage.header.cartQuantity).toHaveText('1');
await productDetailPage.addToCart(2);
await expect(productDetailPage.header.cartQuantity).toHaveText('3');
await productDetailPage.header.openCart();
await expect(checkoutPage.productTitles).toHaveCount(1);
await expect(checkoutPage.quantityOf(hammer.name)).toHaveValue('3');""", story="cart"),
        Template(("rental together",), "a rental together with a bought product gets the rental discount", """\
const hammers = { product: liveProducts.clawHammer, quantity: 2 };
const excavator = { product: liveProducts.excavator, quantity: 1 };
await seedCart([hammers, excavator]);
await checkoutPage.open();
const subtotal = roundCents(lineTotal(hammers.product.price, hammers.quantity) + excavator.product.price);
const { discount, total } = applyDiscount(subtotal, rules.rentalComboDiscountPercent);
await expect(checkoutPage.cartSummaryLabels).toHaveText([messages.cart.subtotalLabel, messages.cart.rentalDiscountLabel]);
await expect(checkoutPage.cartSubtotal).toHaveText(formatPrice(subtotal));
await expect(checkoutPage.cartDiscount).toHaveText(`- ${formatPrice(discount)}`);
await expect(checkoutPage.cartTotal).toHaveText(formatPrice(total));""", story="cart"),
        Template(("rental alone",), "a rental alone gets no discount", """\
await seedCart([{ product: liveProducts.excavator, quantity: 1 }]);
await checkoutPage.open();
await expect(checkoutPage.cartDiscount).toBeHidden();
await expect(checkoutPage.cartTotal).toHaveText(formatPrice(liveProducts.excavator.price));""", story="cart"),
        Template(("more than half",), "more than half eco-friendly items get the eco discount", """\
const goggles = { product: liveProducts.safetyGoggles, quantity: 2 };
const hammer = { product: liveProducts.clawHammer, quantity: 1 };
await seedCart([goggles, hammer]);
await checkoutPage.open();
const subtotal = roundCents(lineTotal(goggles.product.price, goggles.quantity) + hammer.product.price);
const { discount, total } = applyDiscount(subtotal, rules.ecoDiscountPercent);
await expect(checkoutPage.cartSummaryLabels).toHaveText([messages.cart.subtotalLabel, messages.cart.ecoDiscountLabel]);
await expect(checkoutPage.cartEcoDiscount).toHaveText(`- ${formatPrice(discount)}`);
await expect(checkoutPage.cartTotal).toHaveText(formatPrice(total));""", story="cart"),
        Template(("exactly half",), "exactly half eco-friendly items get no eco discount", """\
await seedCart([{ product: liveProducts.safetyGoggles, quantity: 1 }, { product: liveProducts.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await expect(checkoutPage.cartEcoDiscount).toBeHidden();
await expect(checkoutPage.cartTotal).toHaveText(formatPrice(roundCents(liveProducts.safetyGoggles.price + liveProducts.clawHammer.price)));""", story="cart"),
        Template(("per hour",), "a rental in the cart says that its price is per hour", """\
await seedCart([{ product: liveProducts.excavator, quantity: 1 }]);
await checkoutPage.open();
await expect(checkoutPage.rentalNoteOf(liveProducts.excavator.name)).toHaveText(messages.cart.rentalNote);""", story="cart"),
        Template(("continue shopping",), "continue shopping returns to the product list", """\
await seedCart([{ product: liveProducts.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.continueShoppingButton.click();
await expect(page).toHaveURL(routes.home);""", story="cart"),
        Template(("reloaded",), "the cart is kept after the page is reloaded", """\
await seedCart([{ product: liveProducts.clawHammer, quantity: 2 }]);
await checkoutPage.open();
await page.reload();
await expect(checkoutPage.quantityOf(liveProducts.clawHammer.name)).toHaveValue('2');
await expect(checkoutPage.header.cartQuantity).toHaveText('2');""", story="cart"),
        Template(("empty cart shows",), "an empty cart shows a message and no checkout button", """\
test.fail(true, knownBugs.cartPageBlankWithoutCart);
await checkoutPage.open();
await expect(checkoutPage.emptyCartMessage).toHaveText(messages.cart.empty);
await expect(checkoutPage.proceedFromCartButton).toBeHidden();""", story="cart"),
        # ---- Checkout (anonymous; signed-in tests log in through the API: the subject is the checkout, not the
        #      login). Orders are placed only by the test's own e2e customer or an e2e guest ---------------------
        Template(("continue as guest at",), "a visitor must sign in or continue as guest before the address step", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.proceedToSignIn();
await expect(checkoutPage.signInTab).toBeVisible();
await expect(checkoutPage.guestTab).toBeVisible();
await expect(checkoutPage.proceedFromSignInButton).toBeHidden();""", story="checkout"),
        Template(("guest form",), "the guest form shows a required error for every field", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.proceedToSignIn();
await checkoutPage.guestTab.click();
await checkoutPage.guestSubmitButton.click();
await expect(checkoutPage.guestEmailError).toHaveText(messages.checkout.guestRequired.email);
await expect(checkoutPage.guestFirstNameError).toHaveText(messages.checkout.guestRequired.firstName);
await expect(checkoutPage.guestLastNameError).toHaveText(messages.checkout.guestRequired.lastName);
await expect(checkoutPage.proceedAsGuestButton).toBeHidden();""", story="checkout"),
        Template(("guest can place",), "a guest can place a cash-on-delivery order", """\
const guest = buildGuest();
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.proceedToSignIn();
await checkoutPage.continueAsGuest(guest);
await expect(checkoutPage.signInStep).toContainText(messages.checkout.guestProceed(guest.firstName, guest.lastName, guest.email));
await checkoutPage.proceedAsGuestButton.click();
await checkoutPage.enterAddress(buildAddress());
await checkoutPage.payWith(paymentMethods.cashOnDelivery);
await expect(checkoutPage.orderConfirmation).toContainText(messages.checkout.orderThanks);
await expect(checkoutPage.orderConfirmation).toContainText(rules.invoiceNumberPattern);""", smoke=True, story="checkout"),
        Template(("greeted by name",), "a signed-in customer is greeted by name and goes straight to the address", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.proceedToSignIn();
await expect(checkoutPage.signInStep).toContainText(messages.checkout.signedIn(signedInCustomer.firstName, signedInCustomer.lastName));
await checkoutPage.proceedToAddress();
await expect(checkoutPage.countrySelect).toBeVisible();""", story="checkout"),
        Template(("required address field",), "the address step cannot continue while a required field is empty", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToAddressAs(signedInCustomer);
await checkoutPage.fillAddress(buildAddress());
await expect(checkoutPage.proceedFromAddressButton).toBeEnabled();
await checkoutPage.streetInput.fill('');
await expect(checkoutPage.proceedFromAddressButton).toBeDisabled();""", story="checkout"),
        Template(("before a payment method",), "the order cannot be placed before a payment method is chosen", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await expect(checkoutPage.finishButton).toBeDisabled();""", story="checkout"),
        Template(("bank transfer with valid",), "bank transfer with valid details places the order", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await checkoutPage.choosePayment(paymentMethods.bankTransfer);
await checkoutPage.fillBankTransfer(bankTransfers.valid);
await checkoutPage.placeOrder();
await expect(checkoutPage.orderConfirmation).toContainText(rules.invoiceNumberPattern);""", story="checkout"),
        Template(("bank transfer details",), "bank transfer details in the wrong format are refused field by field", """\
const errors = messages.checkout.paymentErrors;
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await checkoutPage.choosePayment(paymentMethods.bankTransfer);
await checkoutPage.fillBankTransfer(bankTransfers.invalid);
await expect(checkoutPage.paymentFieldErrors).toHaveText([errors.bankName, errors.accountName, errors.accountNumber]);
await expect(checkoutPage.finishButton).toBeDisabled();""", story="checkout"),
        Template(("credit card with valid",), "credit card with valid details places the order", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await checkoutPage.choosePayment(paymentMethods.creditCard);
await checkoutPage.fillCreditCard(buildCreditCard());
await checkoutPage.placeOrder();
await expect(checkoutPage.orderConfirmation).toContainText(rules.invoiceNumberPattern);""", story="checkout"),
        Template(("credit card details",), "credit card details in the wrong format are refused field by field", """\
const errors = messages.checkout.paymentErrors;
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await checkoutPage.choosePayment(paymentMethods.creditCard);
await checkoutPage.fillCreditCard(buildCreditCard(invalidCreditCard));
await expect(checkoutPage.paymentFieldErrors).toHaveText([errors.cardNumber, errors.expiryFormat, errors.cvv]);
await expect(checkoutPage.finishButton).toBeDisabled();""", story="checkout"),
        Template(("expired last month",), "a credit card that expired last month is refused", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await checkoutPage.choosePayment(paymentMethods.creditCard);
await checkoutPage.fillCreditCard(buildCreditCard({ expiry: cardExpiry(-1) }));
await expect(checkoutPage.paymentFieldErrors).toHaveText([messages.checkout.paymentErrors.expiryPast]);
await expect(checkoutPage.finishButton).toBeDisabled();""", story="checkout"),
        Template(("expires this month",), "a credit card that expires this month is accepted", """\
test.fail(true, knownBugs.cardExpiringThisMonthRefused);
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await checkoutPage.choosePayment(paymentMethods.creditCard);
await checkoutPage.fillCreditCard(buildCreditCard({ expiry: cardExpiry(0) }));
await checkoutPage.checkPayment();
await expect(checkoutPage.paymentSuccessMessage).toHaveText(messages.checkout.paymentAccepted);""", story="checkout"),
        Template(("empty credit card",), "empty credit card fields are named in the error message", """\
test.fail(true, knownBugs.paymentErrorsUnreadable);
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await checkoutPage.choosePayment(paymentMethods.creditCard);
await checkoutPage.checkPayment();
await expect(checkoutPage.paymentErrorMessage).toContainText(messages.checkout.missingCardNumber);""", story="checkout"),
        Template(("gift card with valid",), "gift card with valid details places the order", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await checkoutPage.choosePayment(paymentMethods.giftCard);
await checkoutPage.fillGiftCard(giftCards.valid);
await checkoutPage.placeOrder();
await expect(checkoutPage.orderConfirmation).toContainText(rules.invoiceNumberPattern);""", story="checkout"),
        Template(("gift card details",), "gift card details in the wrong format are refused field by field", """\
const errors = messages.checkout.paymentErrors;
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await checkoutPage.choosePayment(paymentMethods.giftCard);
await checkoutPage.fillGiftCard(giftCards.invalid);
await expect(checkoutPage.paymentFieldErrors).toHaveText([errors.giftCardNumber, errors.giftCardCode]);
await expect(checkoutPage.finishButton).toBeDisabled();""", story="checkout"),
        Template(("without choosing the instalments",), "buy now pay later cannot be confirmed without choosing the instalments", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await checkoutPage.choosePayment(paymentMethods.buyNowPayLater);
await expect(checkoutPage.finishButton).toBeDisabled();""", story="checkout"),
        Template(("with instalments places",), "buy now pay later with instalments places the order", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await checkoutPage.choosePayment(paymentMethods.buyNowPayLater);
await checkoutPage.chooseInstalments(instalments.three);
await checkoutPage.placeOrder();
await expect(checkoutPage.orderConfirmation).toContainText(rules.invoiceNumberPattern);""", story="checkout"),
        Template(("cart is empty",), "after an order the cart is empty", """\
await seedCart([{ product: products.clawHammer, quantity: 1 }]);
await checkoutPage.open();
await checkoutPage.goToPaymentAs(signedInCustomer, buildAddress());
await checkoutPage.payWith(paymentMethods.cashOnDelivery);
await expect(checkoutPage.orderConfirmation).toContainText(rules.invoiceNumberPattern);
// The site empties the cart in the background (DELETE /carts/<id>) after the confirmation; the counter going
// away shows it is done. Opening another page before that cancels the request and the cart stays filled.
await expect(checkoutPage.header.cartQuantity).toBeHidden();
await checkoutPage.open();
await expect(checkoutPage.header.cartQuantity).toBeHidden();
await expect(checkoutPage.productTitles).toHaveCount(0);
await expect(checkoutPage.proceedFromCartButton).toBeHidden();""", story="checkout"),
        # ---- Catalog (anonymous; the home page product list: paging, sorting, search, filters) ---------------
        Template(("page of nine",), "the product list shows a page of nine products with name and price", """\
await productListPage.open();
await expect(productListPage.productCards).toHaveCount(rules.productsPerPage);
await expect(productListPage.productNames).toHaveCount(rules.productsPerPage);
await expect(productListPage.productPrices).toHaveText(Array(rules.productsPerPage).fill(rules.pricePattern));""", story="catalog"),
        Template(("spread over pages",), "the products are spread over pages and the next page shows other products", """\
await productListPage.open();
const pages = Math.ceil((await api.listing()).length / rules.productsPerPage);
await expect(productListPage.pageButton(pages)).toBeVisible();
await expect(productListPage.pageButton(pages + 1)).toBeHidden();
const firstPage = await productListPage.listedNames();
await productListPage.goToNextPage();
await expect(productListPage.productNames.first()).not.toHaveText(firstPage[0]);
expect(await productListPage.listedNames()).not.toEqual(firstPage);""", story="catalog"),
        Template(("previous page",), "going to the previous page shows the first page again", """\
await productListPage.open();
const firstPage = await productListPage.listedNames();
await productListPage.goToPage(2);
await expect(productListPage.productNames.first()).not.toHaveText(firstPage[0]);
await productListPage.goToPreviousPage();
await expect(productListPage.productNames).toHaveText(firstPage);""", story="catalog"),
        Template(("a to z",), "sorting by name A to Z orders the products alphabetically", """\
await productListPage.open();
await productListPage.sortBy(messages.catalog.sort.nameAscending);
await expect.poll(async () => isAscending(await productListPage.listedNames())).toBe(true);""", story="catalog"),
        Template(("z to a",), "sorting by name Z to A orders the products in reverse alphabetical order", """\
await productListPage.open();
await productListPage.sortBy(messages.catalog.sort.nameDescending);
await expect.poll(async () => isDescending(await productListPage.listedNames())).toBe(true);""", story="catalog"),
        Template(("low to high",), "sorting by price low to high orders the prices ascending", """\
await productListPage.open();
await productListPage.sortBy(messages.catalog.sort.priceLowToHigh);
await expect.poll(async () => isAscending(await productListPage.listedPrices())).toBe(true);""", story="catalog"),
        Template(("high to low",), "sorting by price high to low orders the prices descending", """\
await productListPage.open();
await productListPage.sortBy(messages.catalog.sort.priceHighToLow);
await expect.poll(async () => isDescending(await productListPage.listedPrices())).toBe(true);""", story="catalog"),
        Template(("kept when going",), "the sort order is kept on the next page", """\
await productListPage.open();
await productListPage.sortBy(messages.catalog.sort.priceLowToHigh);
await expect.poll(async () => isAscending(await productListPage.listedPrices())).toBe(true);
const lastPriceOnFirstPage = (await productListPage.listedPrices()).at(-1) ?? 0;
await productListPage.goToNextPage();
await expect.poll(async () => isAscending(await productListPage.listedPrices())).toBe(true);
expect((await productListPage.listedPrices())[0]).toBeGreaterThanOrEqual(lastPriceOnFirstPage);""", story="catalog"),
        Template(("searched term",), "a search shows the searched term and how many products were found", """\
await productListPage.open();
const found = await api.searchNames(searchTerms.pliers);
await productListPage.searchAndWait(searchTerms.pliers);
await expect(productListPage.searchCaption).toHaveText(messages.catalog.searchedFor(searchTerms.pliers));
await expect(productListPage.searchResultCount).toHaveText(messages.catalog.resultCount(found.length, searchTerms.pliers));
await expect(productListPage.productNames).toHaveText(found);""", story="catalog"),
        Template(("not case sensitive",), "searching is not case sensitive", """\
await productListPage.open();
await productListPage.searchAndWait(searchTerms.pliers.toUpperCase());
await expect(productListPage.productNames).toHaveText(await api.searchNames(searchTerms.pliers));""", story="catalog"),
        Template(("without a match",), "a search without a match says that no products were found", """\
await productListPage.open();
await productListPage.searchAndWait(searchTerms.noMatch);
await expect(productListPage.noResults).toHaveText(messages.catalog.noResults);
await expect(productListPage.searchResultCount).toHaveText(messages.catalog.resultCount(0, searchTerms.noMatch));
await expect(productListPage.productCards).toHaveCount(0);""", story="catalog"),
        Template(("shorter than three",), "a search term shorter than the minimum is not searched", """\
await productListPage.open();
const before = await productListPage.listedNames();
await productListPage.search(searchTerms.tooShort);
await expect(productListPage.searchCaption).toBeHidden();
await expect(productListPage.productNames).toHaveText(before);""", story="catalog"),
        Template(("clearing the search",), "clearing the search shows the full product list again", """\
await productListPage.open();
await productListPage.searchAndWait(searchTerms.pliers);
await expect(productListPage.productNames).toHaveText(await api.searchNames(searchTerms.pliers));
await productListPage.clearSearch();
await expect(productListPage.searchCaption).toBeHidden();
await expect(productListPage.productCards).toHaveCount(rules.productsPerPage);
await expect(productListPage.pagination).toBeVisible();""", story="catalog"),
        Template(("by a subcategory",), "filtering by a subcategory shows exactly its products", """\
await productListPage.open();
const pliers = await api.listing({ category: catalog.pliersCategory.label });
await productListPage.toggleFilter(catalog.pliersCategory.label);
await expect(productListPage.productNames).toHaveText(pliers.map((p) => p.name));""", story="catalog"),
        Template(("main category",), "selecting a main category selects all of its subcategories", """\
await productListPage.open();
await productListPage.toggleFilter(catalog.handTools.label);
for (const subcategory of catalog.handTools.subcategories) {
  await expect(productListPage.filter(subcategory), subcategory).toBeChecked();
}""", story="catalog"),
        Template(("by a brand",), "filtering by a brand shows only the products of that brand", """\
await productListPage.open();
const brandProducts = (await api.listing({ brand: catalog.smallBrand.label })).length;
await productListPage.toggleFilter(catalog.smallBrand.label);
await expect(productListPage.productCards).toHaveCount(Math.min(brandProducts, rules.productsPerPage));
await expect(productListPage.pagination).toBeVisible({ visible: brandProducts > rules.productsPerPage });""", story="catalog"),
        Template(("unticking",), "unticking a filter shows the full product list again", """\
await productListPage.open();
const before = await productListPage.listedNames();
const pliers = await api.listing({ category: catalog.pliersCategory.label });
await productListPage.toggleFilter(catalog.pliersCategory.label);
await expect(productListPage.productNames).toHaveText(pliers.map((p) => p.name));
await productListPage.toggleFilter(catalog.pliersCategory.label);
await expect(productListPage.productNames).toHaveText(before);
await expect(productListPage.pagination).toBeVisible();""", story="catalog"),
        Template(("eco-friendly filter",), "the eco-friendly filter shows only products with the eco badge", """\
await productListPage.open();
await productListPage.toggleFilter(catalog.ecoFilterLabel);
const cards = await productListPage.productCards.count();
expect(cards).toBeGreaterThan(0);
await expect(productListPage.ecoBadges).toHaveCount(cards);""", story="catalog"),
        Template(("co2 rating",), "every product card shows its CO2 rating", """\
await productListPage.open();
await expect(productListPage.productCards).toHaveCount(rules.productsPerPage);
await expect(productListPage.co2Ratings).toHaveCount(rules.productsPerPage);""", story="catalog"),
        Template(("out of stock products",), "out of stock products are marked in the list", """\
// Stock from the shop today: visitors of the shared site change it, so no fixed products here.
const listed = await api.listing();
const soldOut = listed.find((p) => !p.inStock);
const available = listed.find((p) => p.inStock);
expect(soldOut, 'an out-of-stock product in the list').toBeDefined();
await productListPage.open();
await productListPage.searchAndWait(soldOut!.name);
await expect(productListPage.outOfStockLabel(soldOut!.name)).toHaveText(messages.catalog.outOfStock);
await productListPage.searchAndWait(available!.name);
await expect(productListPage.product(available!.name)).toBeVisible();
await expect(productListPage.outOfStockLabel(available!.name)).toBeHidden();""", story="catalog"),
        Template(("by default only",), "by default only products up to the default maximum price are listed", """\
await productListPage.open();
await productListPage.sortBy(messages.catalog.sort.priceHighToLow);
await expect.poll(async () => isDescending(await productListPage.listedPrices())).toBe(true);
expect((await productListPage.listedPrices())[0]).toBeLessThanOrEqual(rules.defaultMaxPrice);""", story="catalog"),
        Template(("raising the maximum",), "raising the maximum price lists the more expensive products too", """\
await productListPage.open();
await productListPage.raiseMaxPriceToLimit();
await productListPage.sortBy(messages.catalog.sort.priceHighToLow);
const [mostExpensive] = await api.listing({ maxPrice: rules.priceSliderMax, sort: 'price,desc' });
expect(mostExpensive.price).toBeGreaterThan(rules.defaultMaxPrice);
await expect(productListPage.productNames.first()).toHaveText(mostExpensive.name);
await expect(productListPage.productPrices.first()).toHaveText(formatPrice(mostExpensive.price));""", story="catalog"),
        # ---- Contact (anonymous; valid messages are really sent, recognisable as e2e traffic) ----------------
        Template(("all required fields",), "a complete message is sent and confirmed", """\
await contactPage.open();
await contactPage.send(buildContactMessage());
await expect(contactPage.successMessage).toHaveText(messages.contact.sent);
await expect(contactPage.submitButton).toBeHidden();""", smoke=True, story="contact"),
        Template(("empty .txt",), "an empty .txt attachment is accepted", """\
await contactPage.open();
await contactPage.send(buildContactMessage({ attachment: attachments.emptyText }));
await expect(contactPage.successMessage).toHaveText(messages.contact.sent);""", story="contact"),
        Template(("empty form",), "the empty form shows a required error for every required field", """\
await contactPage.open();
await contactPage.submit();
await expect(contactPage.firstNameError).toHaveText(messages.contact.firstNameRequired);
await expect(contactPage.lastNameError).toHaveText(messages.contact.lastNameRequired);
await expect(contactPage.emailError).toHaveText(messages.contact.emailRequired);
await expect(contactPage.subjectError).toHaveText(messages.contact.subjectRequired);
await expect(contactPage.messageError).toHaveText(messages.contact.messageRequired);
await expect(contactPage.successMessage).toBeHidden();""", story="contact"),
        Template(("invalid email",), "an invalid email address is rejected", """\
await contactPage.open();
await contactPage.send(buildContactMessage({ email: invalidEmails.noAtSign }));
await expect(contactPage.emailError).toHaveText(messages.contact.emailInvalid);
await expect(contactPage.successMessage).toBeHidden();""", story="contact"),
        Template(("shorter than",), "a message one character shorter than the minimum is rejected", """\
await contactPage.open();
await contactPage.send(buildContactMessage({ message: textOfLength(rules.contactMessageMinLength - 1) }));
await expect(contactPage.messageError).toHaveText(messages.contact.messageTooShort);
await expect(contactPage.successMessage).toBeHidden();""", story="contact"),
        Template(("exactly 50",), "a message of exactly the minimum length is accepted", """\
await contactPage.open();
await contactPage.send(buildContactMessage({ message: textOfLength(rules.contactMessageMinLength) }));
await expect(contactPage.messageError).toBeHidden();
await expect(contactPage.successMessage).toHaveText(messages.contact.sent);""", story="contact"),
        Template(("not a .txt",), "an attachment that is not a .txt file is rejected", """\
await contactPage.open();
await contactPage.send(buildContactMessage({ attachment: attachments.emptyPdf }));
await expect(contactPage.attachmentError).toHaveText(messages.contact.attachmentWrongType);
await expect(contactPage.successMessage).toBeHidden();""", story="contact"),
        Template(("with content",), "a .txt attachment with content is rejected", """\
await contactPage.open();
await contactPage.send(buildContactMessage({ attachment: attachments.nonEmptyText }));
await expect(contactPage.attachmentError).toHaveText(messages.contact.attachmentNotEmpty);
await expect(contactPage.successMessage).toBeHidden();""", story="contact"),
        Template(("subject list",), "the subject list offers the six support topics", """\
await contactPage.open();
await expect(contactPage.subjectChoices).toHaveText(subjects.map((s) => s.label));""", story="contact"),

        # ---- Product detail (anonymous) ---------------------------------------------------------------------
        Template(("shows the name",), "the product page shows name, price, description, category, brand, image and CO2 rating", """\
// What the shop holds for the product now (the shared site's category/brand change) is what must be shown.
const product = await api.productDetails(products.combinationPliers.name);
await productListPage.open();
await productListPage.openProduct(product.name);
await expect(productDetailPage.productName).toHaveText(product.name);
await expect(productDetailPage.unitPrice).toHaveText(String(product.price));
await expect(productDetailPage.description).not.toBeEmpty();
await expect(productDetailPage.categoryBadge).toHaveText(product.category);
await expect(productDetailPage.brandBadge).toHaveText(product.brand);
await expect(productDetailPage.image).toHaveAttribute('alt', product.name);
await expect(productDetailPage.co2ActiveRating).toHaveText(product.co2Rating);""", smoke=True, story="product-detail"),
        Template(("specifications table",), "the specifications table lists every specification with its value", """\
const product = await api.productDetails(products.combinationPliers.name);
expect(product.specifications.length).toBeGreaterThan(0);
await productListPage.open();
await productListPage.openProduct(product.name);
await expect(productDetailPage.specificationRows).toHaveCount(product.specifications.length);
for (const specification of product.specifications) {
  await expect(productDetailPage.specificationValue(specification.name)).toHaveText(specification.text);
}""", story="product-detail"),
        Template(("increase and decrease",), "the quantity buttons change the quantity by one and never go below the minimum", """\
await productListPage.open();
await productListPage.openProduct(products.combinationPliers.name);
await productDetailPage.decreaseQuantityButton.click();
await expect(productDetailPage.quantityInput).toHaveValue(String(rules.minQuantity));
await productDetailPage.increaseQuantityButton.click();
await productDetailPage.increaseQuantityButton.click();
await expect(productDetailPage.quantityInput).toHaveValue(String(rules.minQuantity + 2));
await productDetailPage.decreaseQuantityButton.click();
await expect(productDetailPage.quantityInput).toHaveValue(String(rules.minQuantity + 1));""", story="product-detail"),
        Template(("outside 1-99",), "a typed quantity outside the allowed range is corrected to the nearest limit", """\
await productListPage.open();
await productListPage.openProduct(products.combinationPliers.name);
await productDetailPage.typeQuantity(rules.minQuantity - 1);
await expect(productDetailPage.quantityInput).toHaveValue(String(rules.minQuantity));
await productDetailPage.typeQuantity(rules.maxQuantity + 1);
await expect(productDetailPage.quantityInput).toHaveValue(String(rules.maxQuantity));""", story="product-detail"),
        Template(("out of stock",), "an out of stock product cannot be added to the cart", """\
await productListPage.open();
await productListPage.openProduct(products.longNosePliers.name);
await expect(productDetailPage.outOfStock).toHaveText(messages.product.outOfStock);
await expect(productDetailPage.addToCartButton).toBeDisabled();
await expect(productDetailPage.quantityInput).toBeDisabled();
await expect(productDetailPage.increaseQuantityButton).toBeDisabled();
await expect(productDetailPage.decreaseQuantityButton).toBeDisabled();""", story="product-detail"),
        Template(("favourites",), "a visitor who is not logged in cannot add a product to favourites", """\
await productListPage.open();
await productListPage.openProduct(products.combinationPliers.name);
await productDetailPage.addToFavoritesButton.click();
await expect(productDetailPage.toast.message).toHaveText(messages.product.favoritesUnauthorized);""", story="product-detail"),
        Template(("related products",), "related products are other products of the same category", """\
const product = await api.productDetails(products.combinationPliers.name);
await productListPage.open();
await productListPage.openProduct(product.name);
await expect(productDetailPage.relatedProductNames.first()).toBeVisible();
const related = (await productDetailPage.relatedProductNames.allTextContents()).map((name) => name.trim());
expect(related).not.toContain(product.name);
await productDetailPage.openRelated(related[0]);
await expect(productDetailPage.productName).toHaveText(related[0]);
await expect(productDetailPage.categoryBadge).toHaveText(product.category);""", story="product-detail"),
        Template(("unknown product",), "an unknown product address shows no product and nothing to buy", """\
await productDetailPage.openById(unknownProductId);
await expect(productDetailPage.relatedTitle).toBeVisible();
await expect(productDetailPage.productName).toBeHidden();
await expect(productDetailPage.addToCartButton).toBeHidden();""", story="product-detail"),

        # ---- Comparison (anonymous; the selection lives in the browser session) -----------------------------
        Template(("side by side",), "two products are compared side by side with price and availability", """\
const selection = [products.combinationPliers, products.longNosePliers];
await selectForComparison(productListPage, productDetailPage, selection);
await expect(productDetailPage.comparisonBar.bar).toContainText(messages.comparison.selected(selection.length));
await productDetailPage.comparisonBar.compareNow();
await expect(page).toHaveURL(routes.comparison);
await expect(comparisonPage.productNames).toHaveText(selection.map((p) => p.name));
await expect(comparisonPage.prices).toHaveText(selection.map((p) => formatPrice(p.price)));
await expect(comparisonPage.availability).toHaveText([messages.comparison.inStock, messages.comparison.outOfStock]);""",
                 smoke=True, story="comparison"),
        Template(("differences only",), "show differences only hides the specifications the products share", """\
await selectForComparison(productListPage, productDetailPage, [products.combinationPliers, products.longNosePliers]);
await productDetailPage.comparisonBar.compareNow();
await comparisonPage.showDifferencesOnly.check();
for (const name of comparedPliers.sameSpecifications) {
  await expect(comparisonPage.specificationRow(name)).toBeHidden();
}
for (const name of comparedPliers.differentSpecifications) {
  await expect(comparisonPage.specificationRow(name)).toBeVisible();
}""", story="comparison"),
        Template(("removing a product",), "removing a product from the comparison leaves the others", """\
const selection = [products.combinationPliers, products.longNosePliers];
await selectForComparison(productListPage, productDetailPage, selection);
await productDetailPage.comparisonBar.compareNow();
await comparisonPage.removeProduct(selection[1].name);
await expect(comparisonPage.productNames).toHaveText([selection[0].name]);""", story="comparison"),
        Template(("clear all",), "clear all empties the comparison", """\
await selectForComparison(productListPage, productDetailPage, [products.combinationPliers, products.longNosePliers]);
await productDetailPage.comparisonBar.compareNow();
await comparisonPage.clearAllButton.click();
await expect(comparisonPage.emptyMessage).toContainText(messages.comparison.empty);
await expect(comparisonPage.table).toBeHidden();""", story="comparison"),
        Template(("at most",), "no more than the maximum number of products can be compared", """\
test.slow();
const selection = [products.combinationPliers, products.pliers, products.boltCutters, products.slipJointPliers,
  products.clawHammer];
await selectForComparison(productListPage, productDetailPage, selection);
await expect(productDetailPage.comparisonBar.bar).toContainText(messages.comparison.selected(rules.maxComparedProducts));
await productDetailPage.comparisonBar.compareNow();
await expect(comparisonPage.productNames).toHaveCount(rules.maxComparedProducts);""", story="comparison"),
        Template(("nothing selected",), "the comparison with nothing selected explains how to add products", """\
await comparisonPage.open();
await expect(comparisonPage.emptyMessage).toContainText(messages.comparison.empty);
await expect(comparisonPage.browseProductsLink).toBeVisible();
await expect(comparisonPage.table).toBeHidden();""", story="comparison"),

        # ---- Navigation (anonymous) -------------------------------------------------------------------------
        Template(("header links",), "the header links open the home, contact and sign-in pages", """\
await productListPage.open();
await productListPage.header.contactLink.click();
await expect(page).toHaveURL(routes.contact);
await expect(contactPage.heading).toBeVisible();
await productListPage.header.signInLink.click();
await expect(page).toHaveURL(routes.login);
await productListPage.header.logo.click();
await expect(page).toHaveURL(routes.home);
await productListPage.header.contactLink.click();
await productListPage.header.homeLink.click();
await expect(page).toHaveURL(routes.home);""", smoke=True, story="navigation"),
        Template(("categories menu",), "the categories menu lists every category and opens the category page", """\
await productListPage.open();
await productListPage.header.categoriesMenu.click();
await expect(productListPage.header.categoryLinks).toHaveText(categoryMenu);
await productListPage.header.categoryLink(handTools.slug).click();
await expect(page).toHaveURL(routes.category(handTools.slug));
await expect(categoryPage.title).toHaveText(messages.navigation.categoryTitle(handTools.label));
await expect(categoryPage.productNames.first()).toBeVisible();""", story="navigation"),
        Template(("language",), "the chosen language translates the header and survives a reload", """\
await productListPage.open();
await productListPage.header.selectLanguage('de');
await expect(productListPage.header.contactLink).toHaveText(menuLabels.de.contact);
await expect(productListPage.header.categoriesMenu).toHaveText(menuLabels.de.categories);
await expect(productListPage.header.signInLink).toHaveText(menuLabels.de.signIn);
await page.reload();
await expect(productListPage.header.languageSelect).toHaveText(menuLabels.de.language);
await expect(productListPage.header.homeLink).toHaveText(menuLabels.de.home);""", story="navigation"),
        Template(("small screen",), "on a small screen the menu opens from the menu button", """\
await page.setViewportSize(viewports.mobile);
await productListPage.open();
await expect(productListPage.header.contactLink).toBeHidden();
await productListPage.header.menuToggle.click();
await expect(productListPage.header.contactLink).toBeVisible();""", story="navigation"),
        Template(("chat assistant",), "the chat assistant opens with its quick actions and closes", """\
await productListPage.open();
await productListPage.chat.open();
await expect(productListPage.chat.window).toBeVisible();
await expect(productListPage.chat.quickActions).toHaveText(messages.chat.actions);
await productListPage.chat.close();
await expect(productListPage.chat.window).toBeHidden();""", story="navigation"),
        # ---- Registration (anonymous; a valid registration creates a new e2e account on the shared site) -----
        Template(("every field correctly",), "a new customer registers and logs in with the new account", """\
const registration = buildRegistration();
await registerPage.open();
await registerPage.register(registration);
await expect(page).toHaveURL(routes.login);
await loginPage.login(registration.email, registration.password);
await expect(page).toHaveURL(routes.account);
await expect(loginPage.header.userMenu).toContainText(`${registration.firstName} ${registration.lastName}`);""",
                 smoke=True, story="registration"),
        Template(("empty form",), "the empty registration form shows a required error for every field", """\
const required = messages.registration.required;
await registerPage.open();
await registerPage.submit();
await expect(registerPage.firstNameError).toContainText(required.firstName);
await expect(registerPage.lastNameError).toContainText(required.lastName);
await expect(registerPage.dateOfBirthError).toContainText(required.dateOfBirth);
await expect(registerPage.countryError).toContainText(required.country);
await expect(registerPage.postalCodeError).toContainText(required.postalCode);
await expect(registerPage.houseNumberError).toContainText(required.houseNumber);
await expect(registerPage.streetError).toContainText(required.street);
await expect(registerPage.cityError).toContainText(required.city);
await expect(registerPage.stateError).toContainText(required.state);
await expect(registerPage.phoneError).toContainText(required.phone);
await expect(registerPage.emailError).toContainText(required.email);
await expect(registerPage.passwordError).toContainText(required.password);
await expect(page).toHaveURL(routes.register);""", story="registration"),
        Template(("turns 18 today",), "a customer who turns 18 today can register", """\
test.fail(true, knownBugs.eighteenthBirthdayRejected);
await registerPage.open();
await registerPage.register(buildRegistration({ dateOfBirth: isoDateYearsAgo(rules.minCustomerAge) }));
await expect(page).toHaveURL(routes.login);""", story="registration"),
        Template(("yyyy-mm-dd",), "a date of birth in the wrong format is rejected", """\
await registerPage.open();
await registerPage.register(buildRegistration({ dateOfBirth: invalidRegistrationValues.dateOfBirth }));
await expect(registerPage.dateOfBirthError).toHaveText(messages.registration.dateOfBirthFormat);
await expect(page).toHaveURL(routes.register);""", story="registration"),
        Template(("younger than 18",), "a customer one day younger than 18 cannot register", """\
await registerPage.open();
await registerPage.register(buildRegistration({ dateOfBirth: isoDateYearsAgo(rules.minCustomerAge, -1) }));
await expect(registerPage.serverError).toContainText(messages.registration.tooYoung);
await expect(page).toHaveURL(routes.register);""", story="registration"),
        Template(("75 or older",), "a customer aged 75 or older cannot register", """\
test.fail(true, knownBugs.maximumAgeNotEnforced);
await registerPage.open();
await registerPage.register(buildRegistration({ dateOfBirth: isoDateYearsAgo(rules.maxCustomerAge, 1) }));
await expect(registerPage.serverError).toContainText(messages.registration.tooOld);
await expect(page).toHaveURL(routes.register);""", story="registration"),
        Template(("invalid email",), "an invalid email address is rejected at registration", """\
await registerPage.open();
await registerPage.register(buildRegistration({ email: invalidRegistrationValues.email }));
await expect(registerPage.emailError).toHaveText(messages.registration.emailInvalid);
await expect(page).toHaveURL(routes.register);""", story="registration"),
        Template(("already registered",), "an email address that is already registered is rejected", """\
await registerPage.open();
await registerPage.register(buildRegistration({ email: existingCustomerEmail }));
await expect(registerPage.serverError).toContainText(messages.registration.emailTaken);
await expect(page).toHaveURL(routes.register);""", story="registration"),
        Template(("phone number with letters",), "a phone number with letters is rejected", """\
await registerPage.open();
await registerPage.register(buildRegistration({ phone: invalidRegistrationValues.phone }));
await expect(registerPage.phoneError).toHaveText(messages.registration.phoneDigitsOnly);
await expect(page).toHaveURL(routes.register);""", story="registration"),
        Template(("shorter than the minimum",), "a password one character shorter than the minimum is rejected", """\
test.fail(true, knownBugs.passwordTooShortMessageWrong);
await registerPage.open();
await registerPage.register(buildRegistration({ password: buildPassword(rules.passwordMinLength - 1) }));
// The message must name the real minimum; the site says 6 today.
await expect(registerPage.passwordError).toHaveText(messages.registration.passwordTooShort(rules.passwordMinLength));
await expect(page).toHaveURL(routes.register);""", story="registration"),
        Template(("without an uppercase",), "a password missing an uppercase letter, a digit or a symbol is rejected", """\
await registerPage.open();
await registerPage.fill(buildRegistration());
for (const password of Object.values(weakPasswords)) {
  await registerPage.password.fill(password);
  await registerPage.submit();
  await expect(registerPage.passwordError).toHaveText(messages.registration.passwordInvalidCharacters);
}
await expect(page).toHaveURL(routes.register);""", story="registration"),
        Template(("data leak",), "a password that appeared in a data leak is rejected", """\
await registerPage.open();
await registerPage.register(buildRegistration({ password: leakedPassword }));
await expect(registerPage.serverError).toContainText(messages.registration.passwordLeaked);
await expect(page).toHaveURL(routes.register);""", story="registration"),
        Template(("names longer",), "first and last names longer than allowed are rejected", """\
await registerPage.open();
await registerPage.register(
  buildRegistration({
    firstName: textOfLength(rules.firstNameMaxLength + 1),
    lastName: textOfLength(rules.lastNameMaxLength + 1),
  }),
);
await expect(registerPage.serverError).toContainText(messages.registration.firstNameTooLong);
await expect(registerPage.serverError).toContainText(messages.registration.lastNameTooLong);
await expect(page).toHaveURL(routes.register);""", story="registration"),
        Template(("postcode lookup",), "the postcode lookup fills street, city and state", """\
await registerPage.open();
await registerPage.lookUpAddress(buildRegistration());
await expect(registerPage.street).not.toHaveValue('');
await expect(registerPage.city).not.toHaveValue('');
await expect(registerPage.state).not.toHaveValue('');""", story="registration"),
        Template(("four password rules",), "the password field explains the four password rules", """\
await registerPage.open();
await expect(registerPage.passwordHintRules).toHaveText(messages.registration.passwordHint);""", story="registration"),
        Template(("label for every field",), "the registration page shows its heading, a label for every field and the address hint", """\
await registerPage.open();
await expect(registerPage.heading).toHaveText(messages.registration.pageTitle);
// The accessible name comes from the field's own label: proves each label belongs to its field.
for (const [key, field] of registerPage.fieldsByLabel()) {
  await expect(field, key).toHaveAccessibleName(new RegExp(`^${messages.registration.labels[key]}`));
}
await expect(registerPage.addressHint).toHaveText(messages.registration.addressHint);""", story="registration"),
        Template(("in capitals",), "an already registered email typed in capitals is rejected", """\
// newCustomer is our own e2e account: a demo account's address is never re-registered in another case.
await registerPage.open();
await registerPage.register(buildRegistration({ email: newCustomer.email.toUpperCase() }));
await expect(registerPage.serverError).toContainText(messages.registration.emailTaken);
await expect(page).toHaveURL(routes.register);""", story="registration"),
        Template(("eye button",), "the eye button shows and hides the registration password", """\
const password = buildPassword();
await registerPage.open();
await registerPage.password.fill(password);
await expect(registerPage.password).toHaveAttribute('type', 'password');
await registerPage.passwordVisibilityToggle.click();
await expect(registerPage.password).toHaveAttribute('type', 'text');
await expect(registerPage.password).toHaveValue(password);
await registerPage.passwordVisibilityToggle.click();
await expect(registerPage.password).toHaveAttribute('type', 'password');""", story="registration"),
        Template(("strength meter",), "the password strength meter rises from weak to a strong level", """\
test.fail(true, knownBugs.passwordStrengthMeterStuck);
const [weakest, ...stronger] = messages.registration.strengthLevels;
await registerPage.open();
await registerPage.typePassword(weakPasswords.noUppercase.slice(0, 3));
await expect(registerPage.activeStrengthLevel).toHaveText(weakest);
await expect(registerPage.strengthBarFill).not.toHaveAttribute('style', /width: 0%/);
// Every rule met and well over the minimum length: one of the strong levels.
await registerPage.typePassword(buildPassword(rules.passwordMinLength * 2));
await expect(registerPage.activeStrengthLevel).toHaveText(new RegExp(`^(${stronger.slice(1).join('|')})$`));""", story="registration"),
        Template(("address lookup api",), "the postcode lookup fills the street, city and state that the lookup API returns", """\
const registration = buildRegistration();
// Oracle: the shop's own lookup for the same postcode and house number (no fixed address in the test).
const expected = await api.postcodeLookup(registration.countryCode, registration.postalCode, registration.houseNumber);
expect(expected.street, 'the lookup knows this postcode').toBeTruthy();
await registerPage.open();
await registerPage.lookUpAddress(registration);
await expect(registerPage.street).toHaveValue(expected.street!);
await expect(registerPage.city).toHaveValue(expected.city!);
await expect(registerPage.state).toHaveValue(expected.state!);""", story="registration"),
    ),
    fixtures=("page", "loginPage", "productListPage", "productDetailPage", "checkoutPage", "contactPage",
              "comparisonPage", "categoryPage", "registerPage", "accountPage", "api", "newCustomer",
              "signedInCustomer", "seedCart", "liveProducts"),
    imports={
        "test": "../fixtures", "expect": "../fixtures", "anonymous": "../fixtures",
        "users": "@test-support/toolshop/data/users", "unknownUser": "@test-support/toolshop/data/users", "invalidLoginEmails": "@test-support/toolshop/data/users",
        "sqlInjectionPassword": "@test-support/toolshop/data/users", "brokenSessionToken": "@test-support/toolshop/data/users",
        "wrongPasswordFor": "@test-support/toolshop/data/users", "swapCase": "@test-support/toolshop/support/text", "plantSessionToken": "../support/session",
        "products": "@test-support/toolshop/data/catalog", "searchTerms": "@test-support/toolshop/data/catalog", "catalog": "@test-support/toolshop/data/catalog",
        "isAscending": "@test-support/toolshop/support/order", "isDescending": "@test-support/toolshop/support/order", "comparedPliers": "@test-support/toolshop/data/catalog",
        "unknownProductId": "@test-support/toolshop/data/catalog",
        "buildContactMessage": "@test-support/toolshop/data/contact", "attachments": "@test-support/toolshop/data/contact", "invalidEmails": "@test-support/toolshop/data/contact",
        "subjects": "@test-support/toolshop/data/contact",
        "routes": "@test-support/toolshop/data/navigation", "categoryMenu": "@test-support/toolshop/data/navigation", "handTools": "@test-support/toolshop/data/navigation",
        "menuLabels": "@test-support/toolshop/data/navigation", "viewports": "@test-support/toolshop/data/navigation",
        "buildRegistration": "@test-support/toolshop/data/registration", "buildPassword": "@test-support/toolshop/data/registration",
        "weakPasswords": "@test-support/toolshop/data/registration", "leakedPassword": "@test-support/toolshop/data/registration",
        "existingCustomerEmail": "@test-support/toolshop/data/registration", "invalidRegistrationValues": "@test-support/toolshop/data/registration",
        "isoDateYearsAgo": "@test-support/toolshop/support/dates", "knownBugs": "@test-support/toolshop/data/known-bugs",
        "textOfLength": "@test-support/toolshop/support/text", "selectForComparison": "../support/comparison",
        "buildAddress": "@test-support/toolshop/data/checkout", "paymentMethods": "@test-support/toolshop/data/checkout",
        "bankTransfers": "@test-support/toolshop/data/checkout", "buildCreditCard": "@test-support/toolshop/data/checkout",
        "invalidCreditCard": "@test-support/toolshop/data/checkout", "giftCards": "@test-support/toolshop/data/checkout", "instalments": "@test-support/toolshop/data/checkout",
        "buildGuest": "@test-support/toolshop/data/checkout", "paymentMethodList": "@test-support/toolshop/data/checkout",
        "postcodeOfWrongFormat": "@test-support/toolshop/data/checkout", "cardExpiry": "@test-support/toolshop/support/dates",
        "rules": "@test-support/toolshop/data/rules",
        "messages": "@test-support/toolshop/data/messages",
        "formatPrice": "@test-support/toolshop/support/money", "lineTotal": "@test-support/toolshop/support/money",
        "roundCents": "@test-support/toolshop/support/money", "applyDiscount": "@test-support/toolshop/support/money",
    },
    session_start_steps="await productListPage.open();",
    login_steps="await loginPage.loginWithAvailableAccount(users.customers);",
    login_suite="Login",
    flow_suite="Purchase",
)
