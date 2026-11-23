import { test, expect } from '../fixtures';
import { products, searchTerms } from '@test-support/toolshop/data/catalog';
import { buildAddress, paymentMethods } from '@test-support/toolshop/data/checkout';
import { rules } from '@test-support/toolshop/data/rules';
import { messages } from '@test-support/toolshop/data/messages';
import { formatPrice, lineTotal } from '@test-support/toolshop/support/money';

test.describe('Purchase', { tag: '@regression' }, () => {
  test.beforeEach(async ({ productListPage }) => {
    await productListPage.open();
  });

  test('search lists only matching products with their prices', async ({ productListPage, liveProducts }) => {
    const term = searchTerms.clawHammer;
    await productListPage.search(term);
    const names = productListPage.resultNames();
    await expect(names.first()).toBeVisible();
    for (const name of await names.allTextContents()) {
      expect(name).toContain(term);
    }
    await expect(productListPage.product(liveProducts.clawHammer.name)).toContainText(
      formatPrice(liveProducts.clawHammer.price),
    );
  });

  test(
    'adding to the cart shows a notification and updates the counter',
    { tag: '@smoke' },
    async ({ productListPage, productDetailPage }) => {
      const quantity = 2;
      await productListPage.openProduct(products.clawHammer.name);
      await productDetailPage.addToCart(quantity);
      await expect(productDetailPage.toast.message).toHaveText(messages.cart.productAdded);
      await expect(productDetailPage.header.cartQuantity).toHaveText(String(quantity));
    },
  );

  test('cart line total is unit price times quantity', async ({
    productListPage,
    productDetailPage,
    checkoutPage,
    liveProducts,
  }) => {
    const quantity = 3;
    // Today's price from the shop: visitors of the shared site edit products.
    const expectedTotal = formatPrice(lineTotal(liveProducts.clawHammer.price, quantity));
    await productListPage.openProduct(products.clawHammer.name);
    await productDetailPage.addToCart(quantity);
    await expect(productDetailPage.header.cartQuantity).toHaveText(String(quantity));
    await productDetailPage.header.openCart();
    await expect(checkoutPage.cartLine(products.clawHammer.name)).toContainText(expectedTotal);
    await expect(checkoutPage.cartTotal).toHaveText(expectedTotal);
  });

  test('Thor Hammer cannot be added to the cart more than once', async ({ productListPage, productDetailPage }) => {
    await productListPage.openProduct(products.thorHammer.name);
    await productDetailPage.addToCart(rules.maxThorHammers + 1);
    await expect(productDetailPage.toast.message).toHaveText(messages.cart.thorHammerLimit);
    await expect(productDetailPage.header.cartQuantity).toBeHidden();
  });

  test(
    'cash-on-delivery order shows an invoice number',
    { tag: '@smoke' },
    async ({ productListPage, productDetailPage, checkoutPage, signedInCustomer }) => {
      await productListPage.openProduct(products.clawHammer.name);
      await productDetailPage.addToCart();
      await expect(productDetailPage.header.cartQuantity).toHaveText('1');
      await productDetailPage.header.openCart();
      await checkoutPage.proceedToSignIn();
      await expect(checkoutPage.signInStep).toContainText(
        messages.checkout.signedIn(signedInCustomer.firstName, signedInCustomer.lastName),
      );
      await checkoutPage.proceedToAddress();
      await checkoutPage.enterAddress(buildAddress());
      await checkoutPage.payWith(paymentMethods.cashOnDelivery);
      await expect(checkoutPage.orderConfirmation).toContainText(messages.checkout.orderThanks);
      await expect(checkoutPage.orderConfirmation).toContainText(rules.invoiceNumberPattern);
    },
  );
});
