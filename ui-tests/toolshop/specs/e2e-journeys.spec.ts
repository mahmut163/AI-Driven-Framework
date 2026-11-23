import { test, expect } from '../fixtures';
import { catalog, searchTerms } from '@test-support/toolshop/data/catalog';
import { buildAddress, buildCreditCard, paymentMethods } from '@test-support/toolshop/data/checkout';
import { buildRegistration } from '@test-support/toolshop/data/registration';
import { messages } from '@test-support/toolshop/data/messages';
import { routes } from '@test-support/toolshop/data/navigation';
import { rules } from '@test-support/toolshop/data/rules';
import {
  applyDiscount,
  formatInvoiceAmount,
  formatPrice,
  lineTotal,
  roundCents,
} from '@test-support/toolshop/support/money';
import { logInThroughTheForm, registerThroughTheForm } from '../support/journeys';

/**
 * End-to-end journeys: a real customer's whole way through the shop, from the first page to the stored order.
 * Each journey is a different story, not the same purchase with another payment method (those are checked one by
 * one in the checkout module tests). Nothing is prepared through the API: every account, cart and order is made on
 * the screens; the API is used only at the end, to check that what the screen showed was really stored.
 * Each journey uses its own new e2e account, so the journeys run in parallel without touching each other.
 */
test.describe('End-to-end journeys', { tag: ['@e2e', '@regression'] }, () => {
  // A journey goes through registration, login, shopping and checkout on a remote site: far longer than one
  // module test. test.slow() triples the timeout from settings.json (runner.test_timeout_ms).
  test.slow();

  test('a new customer finds products, edits the cart, pays by card and finds the invoice', async ({
    page,
    api,
    registerPage,
    loginPage,
    productListPage,
    productDetailPage,
    checkoutPage,
    invoicesPage,
    liveProducts,
  }) => {
    const customer = buildRegistration();
    const hammer = liveProducts.clawHammer;
    const goggles = liveProducts.safetyGoggles;
    const hammers = 3;

    // 1. A new visitor registers and logs in.
    await registerThroughTheForm(page, registerPage, customer);
    await logInThroughTheForm(page, loginPage, customer);

    // 2. Browses: the Pliers category, most expensive first, and looks at one product closely.
    await productListPage.open();
    await productListPage.toggleFilter(catalog.pliersCategory.label);
    await productListPage.sortBy(messages.catalog.sort.priceHighToLow);
    // The exact pliers, most expensive first. Web-first: the list re-renders a moment after the filter and the sort.
    const pliersByPrice = await api.listing({ category: catalog.pliersCategory.label, sort: 'price,desc' });
    await expect(productListPage.productNames).toHaveText(pliersByPrice.map((p) => p.name));
    // Takes the most expensive one in stock (the shared site's catalog changes, so it is chosen, not fixed).
    const pliers = pliersByPrice.find((p) => p.inStock);
    if (!pliers) throw new Error('Test data setup failed: no pliers in stock on the site');
    const total = roundCents(lineTotal(hammer.price, hammers) + pliers.price);
    await productListPage.product(pliers.name).click();
    await expect(productDetailPage.productName).toHaveText(pliers.name);
    await expect(productDetailPage.unitPrice).toHaveText(String(pliers.price));
    await productDetailPage.addToCart();
    await expect(productDetailPage.toast.message).toHaveText(messages.cart.productAdded);
    await expect(productDetailPage.header.cartQuantity).toHaveText('1');

    // 3. Finds two more products by searching.
    await productListPage.open();
    await productListPage.openProduct(searchTerms.clawHammer);
    await productDetailPage.addToCart(2);
    await expect(productDetailPage.header.cartQuantity).toHaveText('3');
    await productListPage.open();
    await productListPage.openProduct(goggles.name);
    await productDetailPage.addToCart();
    await expect(productDetailPage.header.cartQuantity).toHaveText('4');

    // 4. Changes their mind in the cart: one more hammer, no goggles.
    await productDetailPage.header.openCart();
    await checkoutPage.setQuantity(hammer.name, hammers);
    await checkoutPage.remove(goggles.name);
    await expect(checkoutPage.productTitles).toHaveText([pliers.name, hammer.name]);
    await expect(checkoutPage.linePriceOf(hammer.name)).toHaveText(formatPrice(lineTotal(hammer.price, hammers)));
    await expect(checkoutPage.cartTotal).toHaveText(formatPrice(total));

    // 5. Pays by card.
    await checkoutPage.goToPaymentAs(customer, buildAddress());
    await checkoutPage.choosePayment(paymentMethods.creditCard);
    await checkoutPage.fillCreditCard(buildCreditCard());
    await checkoutPage.placeOrder();
    await expect(checkoutPage.orderConfirmation).toContainText(messages.checkout.orderThanks);
    const invoiceNumber = await checkoutPage.confirmedInvoiceNumber();

    // 6. Finds the order in the account, with the same lines and total. (The PDF is made minutes later by a
    //    background job: checked on its own in invoices.spec.ts, not in this journey.)
    await checkoutPage.header.openMyInvoices();
    await expect(invoicesPage.invoiceRow(invoiceNumber)).toContainText(formatPrice(total));
    await invoicesPage.openInvoice(invoiceNumber);
    await expect(invoicesPage.invoiceNumberField).toHaveValue(invoiceNumber);
    await expect(invoicesPage.totalField).toHaveValue(formatInvoiceAmount(total));
    await expect(invoicesPage.paymentMethodField).toHaveValue(paymentMethods.creditCard);
    await expect(invoicesPage.invoiceLines).toHaveCount(2);
    await expect(invoicesPage.invoiceLine(hammer.name)).toContainText(String(hammers));
    await expect(invoicesPage.invoiceLine(pliers.name)).toBeVisible();
    await expect(invoicesPage.downloadPdfButton).toBeVisible();

    // 7. The order the screens showed is the order the shop stored.
    const stored = await api.invoicesOf(customer.email, customer.password);
    expect(stored.map((invoice) => [invoice.invoice_number, invoice.total])).toEqual([[invoiceNumber, total]]);
  });

  test('a visitor fills the cart, creates an account at checkout, orders and finds the order after signing in again', async ({
    page,
    registerPage,
    loginPage,
    productListPage,
    productDetailPage,
    checkoutPage,
    invoicesPage,
    liveProducts,
  }) => {
    const customer = buildRegistration();
    const hammer = liveProducts.clawHammer;
    const pliers = liveProducts.combinationPliers;
    const total = roundCents(hammer.price + pliers.price);

    // 1. Shops without an account.
    await productListPage.open();
    // Each add is confirmed by the cart counter before the next page opens: leaving earlier can drop the add.
    await productListPage.openProduct(hammer.name);
    await productDetailPage.addToCart();
    await expect(productDetailPage.header.cartQuantity).toHaveText('1');
    await productListPage.open();
    await productListPage.openProduct(pliers.name);
    await productDetailPage.addToCart();
    await expect(productDetailPage.header.cartQuantity).toHaveText('2');
    await productDetailPage.header.openCart();
    await expect(checkoutPage.cartTotal).toHaveText(formatPrice(total));

    // 2. At the sign-in step decides to create an account, then logs in.
    await checkoutPage.proceedToSignIn();
    await checkoutPage.goToRegistration();
    await expect(page).toHaveURL(routes.register);
    await registerPage.register(customer);
    await expect(page).toHaveURL(routes.login);
    await logInThroughTheForm(page, loginPage, customer);

    // 3. The cart filled as a visitor is still there.
    await loginPage.header.openCart();
    await expect(checkoutPage.productTitles).toHaveText([hammer.name, pliers.name]);
    await expect(checkoutPage.cartTotal).toHaveText(formatPrice(total));

    // 4. Orders as the new customer.
    await checkoutPage.goToPaymentAs(customer, buildAddress());
    await checkoutPage.payWith(paymentMethods.cashOnDelivery);
    const invoiceNumber = await checkoutPage.confirmedInvoiceNumber();

    // 5. Leaves, comes back later and finds the order.
    await checkoutPage.header.signOut();
    await expect(checkoutPage.header.signInLink).toBeVisible();
    await logInThroughTheForm(page, loginPage, customer);
    await loginPage.header.openMyInvoices();
    await expect(page).toHaveURL(routes.invoices);
    await expect(invoicesPage.invoiceRows).toHaveCount(1);
    await expect(invoicesPage.invoiceRow(invoiceNumber)).toContainText(formatPrice(total));
  });

  test('renting a machine with a bought tool gives the combination discount up to the invoice', async ({
    page,
    registerPage,
    loginPage,
    rentalsPage,
    productListPage,
    productDetailPage,
    checkoutPage,
    invoicesPage,
    liveProducts,
  }) => {
    const customer = buildRegistration();
    const subtotal = roundCents(liveProducts.excavator.price + liveProducts.clawHammer.price);
    const { discount, total } = applyDiscount(subtotal, rules.rentalComboDiscountPercent);

    await registerThroughTheForm(page, registerPage, customer);
    await logInThroughTheForm(page, loginPage, customer);

    await rentalsPage.header.openCategory('rentals');
    await rentalsPage.openRental(liveProducts.excavator.name);
    await productDetailPage.rent();
    await expect(productDetailPage.header.cartQuantity).toHaveText('1');
    await productListPage.open();
    await productListPage.openProduct(liveProducts.clawHammer.name);
    await productDetailPage.addToCart();
    await expect(productDetailPage.header.cartQuantity).toHaveText('2');

    await productDetailPage.header.openCart();
    await expect(checkoutPage.cartSubtotal).toHaveText(formatPrice(subtotal));
    await expect(checkoutPage.cartDiscount).toHaveText(`- ${formatPrice(discount)}`);
    await expect(checkoutPage.cartTotal).toHaveText(formatPrice(total));
    await checkoutPage.goToPaymentAs(customer, buildAddress());
    await checkoutPage.payWith(paymentMethods.cashOnDelivery);
    const invoiceNumber = await checkoutPage.confirmedInvoiceNumber();

    await checkoutPage.header.openMyInvoices();
    await invoicesPage.openInvoice(invoiceNumber);
    await expect(invoicesPage.subtotalField).toHaveValue(formatInvoiceAmount(subtotal));
    await expect(invoicesPage.discountField).toHaveValue(formatInvoiceAmount(discount));
    await expect(invoicesPage.totalField).toHaveValue(formatInvoiceAmount(total));
  });
});
