import { test, expect, anonymous } from '../fixtures';
import { products, unknownProductId } from '@test-support/toolshop/data/catalog';
import { rules } from '@test-support/toolshop/data/rules';
import { messages } from '@test-support/toolshop/data/messages';

test.describe('Product detail', { tag: '@regression' }, () => {
  // These tests start in a clean browser, without the saved session.
  test.use(anonymous);

  test(
    'the product page shows name, price, description, category, brand, image and CO2 rating',
    { tag: '@smoke' },
    async ({ productListPage, productDetailPage, api }) => {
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
      await expect(productDetailPage.co2ActiveRating).toHaveText(product.co2Rating);
    },
  );

  test('the specifications table lists every specification with its value', async ({
    productListPage,
    productDetailPage,
    api,
  }) => {
    const product = await api.productDetails(products.combinationPliers.name);
    expect(product.specifications.length).toBeGreaterThan(0);
    await productListPage.open();
    await productListPage.openProduct(product.name);
    await expect(productDetailPage.specificationRows).toHaveCount(product.specifications.length);
    for (const specification of product.specifications) {
      await expect(productDetailPage.specificationValue(specification.name)).toHaveText(specification.text);
    }
  });

  test('the quantity buttons change the quantity by one and never go below the minimum', async ({
    productListPage,
    productDetailPage,
  }) => {
    await productListPage.open();
    await productListPage.openProduct(products.combinationPliers.name);
    await productDetailPage.decreaseQuantityButton.click();
    await expect(productDetailPage.quantityInput).toHaveValue(String(rules.minQuantity));
    await productDetailPage.increaseQuantityButton.click();
    await productDetailPage.increaseQuantityButton.click();
    await expect(productDetailPage.quantityInput).toHaveValue(String(rules.minQuantity + 2));
    await productDetailPage.decreaseQuantityButton.click();
    await expect(productDetailPage.quantityInput).toHaveValue(String(rules.minQuantity + 1));
  });

  test('a typed quantity outside the allowed range is corrected to the nearest limit', async ({
    productListPage,
    productDetailPage,
  }) => {
    await productListPage.open();
    await productListPage.openProduct(products.combinationPliers.name);
    await productDetailPage.typeQuantity(rules.minQuantity - 1);
    await expect(productDetailPage.quantityInput).toHaveValue(String(rules.minQuantity));
    await productDetailPage.typeQuantity(rules.maxQuantity + 1);
    await expect(productDetailPage.quantityInput).toHaveValue(String(rules.maxQuantity));
  });

  test('an out of stock product cannot be added to the cart', async ({ productListPage, productDetailPage }) => {
    await productListPage.open();
    await productListPage.openProduct(products.longNosePliers.name);
    await expect(productDetailPage.outOfStock).toHaveText(messages.product.outOfStock);
    await expect(productDetailPage.addToCartButton).toBeDisabled();
    await expect(productDetailPage.quantityInput).toBeDisabled();
    await expect(productDetailPage.increaseQuantityButton).toBeDisabled();
    await expect(productDetailPage.decreaseQuantityButton).toBeDisabled();
  });

  test('a visitor who is not logged in cannot add a product to favourites', async ({
    productListPage,
    productDetailPage,
  }) => {
    await productListPage.open();
    await productListPage.openProduct(products.combinationPliers.name);
    await productDetailPage.addToFavoritesButton.click();
    await expect(productDetailPage.toast.message).toHaveText(messages.product.favoritesUnauthorized);
  });

  test('related products are other products of the same category', async ({
    productListPage,
    productDetailPage,
    api,
  }) => {
    const product = await api.productDetails(products.combinationPliers.name);
    await productListPage.open();
    await productListPage.openProduct(product.name);
    await expect(productDetailPage.relatedProductNames.first()).toBeVisible();
    const related = (await productDetailPage.relatedProductNames.allTextContents()).map((name) => name.trim());
    expect(related).not.toContain(product.name);
    await productDetailPage.openRelated(related[0]);
    await expect(productDetailPage.productName).toHaveText(related[0]);
    await expect(productDetailPage.categoryBadge).toHaveText(product.category);
  });

  test('an unknown product address shows no product and nothing to buy', async ({ productDetailPage }) => {
    await productDetailPage.openById(unknownProductId);
    await expect(productDetailPage.relatedTitle).toBeVisible();
    await expect(productDetailPage.productName).toBeHidden();
    await expect(productDetailPage.addToCartButton).toBeHidden();
  });
});
