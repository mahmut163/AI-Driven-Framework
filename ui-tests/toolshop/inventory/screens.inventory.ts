import { test, anonymous } from '../fixtures';
import { captureInventory } from '../../shared/inventory';
import { products } from '@test-support/toolshop/data/catalog';
import { buildAddress, paymentMethodList } from '@test-support/toolshop/data/checkout';

/**
 * Screen inventory of the Toolshop: brings every screen into the state a customer sees and records what it offers
 * (ui-tests/shared/inventory.ts). Not a test of the shop: nothing is asserted here. The comparison with the reviewed
 * baseline (test-design/toolshop/inventory) is done by `python -m qa_agents.cli.inventory diff toolshop`.
 *
 *   npm run inventory:toolshop           capture + compare
 *   npm run inventory:toolshop:accept    take the last capture as the new baseline (after review)
 *
 * Same rules as the tests: accounts and orders only for the run's own e2e customer, nothing is paid for real.
 */
test.describe('Screen inventory', { tag: '@inventory' }, () => {
  test.use(anonymous);

  test('home: product list, sorting, search and filters', async ({ page, productListPage }) => {
    await productListPage.open();
    await captureInventory(page, 'home', {
      // Category and brand lists, product cards and paging hold the shared site's data.
      volatile: ['#filters fieldset:nth-of-type(1)', '#filters fieldset:nth-of-type(2)', '.col-md-9', 'app-pagination'],
    });
  });

  test('product detail', async ({ page, productListPage, productDetailPage }) => {
    await productListPage.open();
    await productListPage.openProduct(products.combinationPliers.name);
    await productDetailPage.productName.waitFor();
    // Related products and the rows of the specification table are product data of the shared catalog.
    await captureInventory(page, 'product-detail', { volatile: ['.card', '[data-test="product-specs"] tbody'] });
  });

  test('login, registration and contact forms', async ({ page, loginPage, registerPage, contactPage }) => {
    await loginPage.open();
    await captureInventory(page, 'login');
    await registerPage.open();
    await registerPage.submitButton.waitFor();
    await captureInventory(page, 'register');
    await contactPage.open();
    await contactPage.heading.waitFor();
    await captureInventory(page, 'contact');
  });

  test('cart and the sign-in step of the checkout', async ({ page, checkoutPage, seedCart }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.productTitles.first().waitFor();
    await captureInventory(page, 'cart');
    await checkoutPage.proceedToSignIn();
    await checkoutPage.signInTab.waitFor();
    await captureInventory(page, 'checkout-sign-in');
    await checkoutPage.guestTab.click();
    await checkoutPage.guestEmailInput.waitFor();
    await captureInventory(page, 'checkout-guest');
  });

  test('address and payment steps, one capture per payment method', async ({
    page,
    checkoutPage,
    signedInCustomer,
    seedCart,
  }) => {
    await seedCart([{ product: products.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.goToAddressAs(signedInCustomer);
    // The lookup spinner shows only while the saved address is being looked up: timing, not structure.
    await captureInventory(page, 'checkout-address', { volatile: ['[data-test="postcode-lookup-loading"]'] });
    await checkoutPage.enterAddress(buildAddress());
    await checkoutPage.paymentMethodSelect.waitFor();
    await captureInventory(page, 'checkout-payment');
    for (const method of paymentMethodList) {
      await checkoutPage.choosePayment(method);
      await captureInventory(page, `checkout-payment-${method.toLowerCase().replace(/\s+/g, '-')}`);
    }
  });

  test('invoice list and invoice details', async ({ page, signedInCustomer, placedOrder, invoicesPage }) => {
    const order = await placedOrder([{ product: products.clawHammer, quantity: 1 }], { customer: signedInCustomer });
    await invoicesPage.open();
    await invoicesPage.invoiceRow(order.invoiceNumber).waitFor();
    // Invoice rows are this customer's orders: data, not structure.
    await captureInventory(page, 'invoice-list', { volatile: ['app-invoices tbody'] });
    await invoicesPage.openDetails(order.id);
    await invoicesPage.downloadPdfButton.waitFor();
    await captureInventory(page, 'invoice-details');
  });
});
