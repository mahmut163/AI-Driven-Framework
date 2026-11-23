import { test, expect, anonymous } from '../fixtures';
import { routes } from '@test-support/toolshop/data/navigation';
import { knownBugs } from '@test-support/toolshop/data/known-bugs';
import { rules } from '@test-support/toolshop/data/rules';
import { messages } from '@test-support/toolshop/data/messages';
import { formatPrice, lineTotal, roundCents, applyDiscount } from '@test-support/toolshop/support/money';

test.describe('Cart', { tag: '@regression' }, () => {
  // These tests start in a clean browser, without the saved session.
  test.use(anonymous);

  test('the cart lists every product with its price, quantity and line total', async ({
    checkoutPage,
    seedCart,
    liveProducts,
  }) => {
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
    await expect(checkoutPage.cartTotal).toHaveText(formatPrice(roundCents(hammersTotal + pliersTotal)));
  });

  test('changing a quantity updates the line total and the cart total', async ({
    checkoutPage,
    seedCart,
    liveProducts,
  }) => {
    const hammer = liveProducts.clawHammer;
    const newQuantity = 3;
    await seedCart([{ product: hammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.setQuantity(hammer.name, newQuantity);
    await expect(checkoutPage.toast.withText(messages.cart.quantityUpdated)).toBeVisible();
    await expect(checkoutPage.linePriceOf(hammer.name)).toHaveText(formatPrice(lineTotal(hammer.price, newQuantity)));
    await expect(checkoutPage.cartTotal).toHaveText(formatPrice(lineTotal(hammer.price, newQuantity)));
  });

  test('a quantity below the minimum is corrected to the minimum', async ({ checkoutPage, seedCart, liveProducts }) => {
    const hammer = liveProducts.clawHammer;
    await seedCart([{ product: hammer, quantity: 2 }]);
    await checkoutPage.open();
    await checkoutPage.setQuantity(hammer.name, rules.minQuantity - 1);
    await expect(checkoutPage.quantityOf(hammer.name)).toHaveValue(String(rules.minQuantity));
    await expect(checkoutPage.linePriceOf(hammer.name)).toHaveText(
      formatPrice(lineTotal(hammer.price, rules.minQuantity)),
    );
  });

  test('a quantity above the maximum is limited to the maximum with a warning', async ({
    checkoutPage,
    seedCart,
    liveProducts,
  }) => {
    const pliers = liveProducts.slipJointPliers;
    await seedCart([{ product: pliers, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.setQuantity(pliers.name, rules.maxQuantity + 1);
    await expect(checkoutPage.toast.withText(messages.cart.maxQuantity)).toBeVisible();
    await expect(checkoutPage.quantityOf(pliers.name)).toHaveValue(String(rules.maxQuantity));
    await expect(checkoutPage.linePriceOf(pliers.name)).toHaveText(
      formatPrice(lineTotal(pliers.price, rules.maxQuantity)),
    );
  });

  test('removing a product updates the cart total', async ({ checkoutPage, seedCart, liveProducts }) => {
    const hammer = liveProducts.clawHammer;
    const pliers = liveProducts.combinationPliers;
    await seedCart([
      { product: hammer, quantity: 1 },
      { product: pliers, quantity: 1 },
    ]);
    await checkoutPage.open();
    await checkoutPage.remove(hammer.name);
    await expect(checkoutPage.toast.withText(messages.cart.productDeleted)).toBeVisible();
    await expect(checkoutPage.cartLine(hammer.name)).toHaveCount(0);
    await expect(checkoutPage.cartTotal).toHaveText(formatPrice(pliers.price));
  });

  test('removing the last product leaves an empty cart', async ({ checkoutPage, seedCart, liveProducts }) => {
    await seedCart([{ product: liveProducts.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.remove(liveProducts.clawHammer.name);
    await expect(checkoutPage.emptyCartMessage).toHaveText(messages.cart.empty);
    await expect(checkoutPage.proceedFromCartButton).toBeHidden();
  });

  test('adding the same product twice adds up in one cart line', async ({
    productListPage,
    productDetailPage,
    checkoutPage,
    liveProducts,
  }) => {
    const hammer = liveProducts.clawHammer;
    await productListPage.open();
    await productListPage.openProduct(hammer.name);
    await productDetailPage.addToCart(1);
    await expect(productDetailPage.header.cartQuantity).toHaveText('1');
    await productDetailPage.addToCart(2);
    await expect(productDetailPage.header.cartQuantity).toHaveText('3');
    await productDetailPage.header.openCart();
    await expect(checkoutPage.productTitles).toHaveCount(1);
    await expect(checkoutPage.quantityOf(hammer.name)).toHaveValue('3');
  });

  test('a rental together with a bought product gets the rental discount', async ({
    checkoutPage,
    seedCart,
    liveProducts,
  }) => {
    const hammers = { product: liveProducts.clawHammer, quantity: 2 };
    const excavator = { product: liveProducts.excavator, quantity: 1 };
    await seedCart([hammers, excavator]);
    await checkoutPage.open();
    const subtotal = roundCents(lineTotal(hammers.product.price, hammers.quantity) + excavator.product.price);
    const { discount, total } = applyDiscount(subtotal, rules.rentalComboDiscountPercent);
    await expect(checkoutPage.cartSummaryLabels).toHaveText([
      messages.cart.subtotalLabel,
      messages.cart.rentalDiscountLabel,
    ]);
    await expect(checkoutPage.cartSubtotal).toHaveText(formatPrice(subtotal));
    await expect(checkoutPage.cartDiscount).toHaveText(`- ${formatPrice(discount)}`);
    await expect(checkoutPage.cartTotal).toHaveText(formatPrice(total));
  });

  test('a rental alone gets no discount', async ({ checkoutPage, seedCart, liveProducts }) => {
    await seedCart([{ product: liveProducts.excavator, quantity: 1 }]);
    await checkoutPage.open();
    await expect(checkoutPage.cartDiscount).toBeHidden();
    await expect(checkoutPage.cartTotal).toHaveText(formatPrice(liveProducts.excavator.price));
  });

  test('more than half eco-friendly items get the eco discount', async ({ checkoutPage, seedCart, liveProducts }) => {
    const goggles = { product: liveProducts.safetyGoggles, quantity: 2 };
    const hammer = { product: liveProducts.clawHammer, quantity: 1 };
    await seedCart([goggles, hammer]);
    await checkoutPage.open();
    const subtotal = roundCents(lineTotal(goggles.product.price, goggles.quantity) + hammer.product.price);
    const { discount, total } = applyDiscount(subtotal, rules.ecoDiscountPercent);
    await expect(checkoutPage.cartSummaryLabels).toHaveText([
      messages.cart.subtotalLabel,
      messages.cart.ecoDiscountLabel,
    ]);
    await expect(checkoutPage.cartEcoDiscount).toHaveText(`- ${formatPrice(discount)}`);
    await expect(checkoutPage.cartTotal).toHaveText(formatPrice(total));
  });

  test('exactly half eco-friendly items get no eco discount', async ({ checkoutPage, seedCart, liveProducts }) => {
    await seedCart([
      { product: liveProducts.safetyGoggles, quantity: 1 },
      { product: liveProducts.clawHammer, quantity: 1 },
    ]);
    await checkoutPage.open();
    await expect(checkoutPage.cartEcoDiscount).toBeHidden();
    await expect(checkoutPage.cartTotal).toHaveText(
      formatPrice(roundCents(liveProducts.safetyGoggles.price + liveProducts.clawHammer.price)),
    );
  });

  test('a rental in the cart says that its price is per hour', async ({ checkoutPage, seedCart, liveProducts }) => {
    await seedCart([{ product: liveProducts.excavator, quantity: 1 }]);
    await checkoutPage.open();
    await expect(checkoutPage.rentalNoteOf(liveProducts.excavator.name)).toHaveText(messages.cart.rentalNote);
  });

  test('continue shopping returns to the product list', async ({ page, checkoutPage, seedCart, liveProducts }) => {
    await seedCart([{ product: liveProducts.clawHammer, quantity: 1 }]);
    await checkoutPage.open();
    await checkoutPage.continueShoppingButton.click();
    await expect(page).toHaveURL(routes.home);
  });

  test('the cart is kept after the page is reloaded', async ({ page, checkoutPage, seedCart, liveProducts }) => {
    await seedCart([{ product: liveProducts.clawHammer, quantity: 2 }]);
    await checkoutPage.open();
    await page.reload();
    await expect(checkoutPage.quantityOf(liveProducts.clawHammer.name)).toHaveValue('2');
    await expect(checkoutPage.header.cartQuantity).toHaveText('2');
  });

  test('an empty cart shows a message and no checkout button', async ({ checkoutPage }) => {
    test.fail(true, knownBugs.cartPageBlankWithoutCart);
    await checkoutPage.open();
    await expect(checkoutPage.emptyCartMessage).toHaveText(messages.cart.empty);
    await expect(checkoutPage.proceedFromCartButton).toBeHidden();
  });

  test('the cart shows the checkout steps, the column headings and a label for each quantity', async ({
    checkoutPage,
    seedCart,
    liveProducts,
  }) => {
    const hammer = liveProducts.clawHammer;
    await seedCart([{ product: hammer, quantity: 1 }]);
    await checkoutPage.open();
    await expect(checkoutPage.stepLabels).toHaveText(messages.checkout.steps);
    await expect(checkoutPage.currentStepLabel).toHaveText(messages.checkout.steps[0]);
    await expect(checkoutPage.cartColumnHeadings).toHaveText(messages.cart.columns);
    await expect(checkoutPage.quantityOf(hammer.name)).toHaveAccessibleName(messages.cart.quantityLabel(hammer.name));
  });

  test('each cart line shows the unit price and the line total is unit price times quantity', async ({
    checkoutPage,
    seedCart,
    liveProducts,
  }) => {
    const hammers = { product: liveProducts.clawHammer, quantity: 3 };
    const goggles = { product: liveProducts.safetyGoggles, quantity: 2 };
    await seedCart([hammers, goggles]);
    await checkoutPage.open();
    for (const { product, quantity } of [hammers, goggles]) {
      await expect(checkoutPage.unitPriceOf(product.name)).toHaveText(formatPrice(product.price));
      await expect(checkoutPage.linePriceOf(product.name)).toHaveText(formatPrice(lineTotal(product.price, quantity)));
    }
  });

  test('the remove button can be reached by keyboard and has a name', async ({
    page,
    checkoutPage,
    seedCart,
    liveProducts,
  }) => {
    test.fail(true, knownBugs.cartRemoveButtonNotAccessible);
    const hammer = liveProducts.clawHammer;
    await seedCart([{ product: hammer, quantity: 1 }]);
    await checkoutPage.open();
    // Tab from the quantity field: the next stop in the line must be its remove button.
    await checkoutPage.quantityOf(hammer.name).focus();
    await page.keyboard.press('Tab');
    await expect(checkoutPage.removeButtonOf(hammer.name)).toBeFocused();
    await expect(checkoutPage.removeButtonOf(hammer.name)).toHaveAccessibleName(/\S/);
    await page.keyboard.press('Enter');
    await expect(checkoutPage.cartLine(hammer.name)).toHaveCount(0);
  });

  test('the header cart counter follows quantity changes and removals in the cart', async ({
    checkoutPage,
    seedCart,
    liveProducts,
  }) => {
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
    await expect(checkoutPage.header.cartQuantity).toHaveText('3');
  });

  test('the eco discount in the cart is shown in green', async ({ checkoutPage, seedCart, liveProducts }) => {
    await seedCart([
      { product: liveProducts.safetyGoggles, quantity: 2 },
      { product: liveProducts.clawHammer, quantity: 1 },
    ]);
    await checkoutPage.open();
    await expect(checkoutPage.cartEcoDiscount).toBeVisible();
    // Green marks a saving, the same colour as on the invoice (INV-S11).
    await expect(checkoutPage.cartEcoDiscount).toHaveCSS('color', rules.successColor);
  });
});
