import { test, expect, anonymous } from '../fixtures';
import { products, comparedPliers } from '@test-support/toolshop/data/catalog';
import { routes } from '@test-support/toolshop/data/navigation';
import { selectForComparison } from '../support/comparison';
import { rules } from '@test-support/toolshop/data/rules';
import { messages } from '@test-support/toolshop/data/messages';
import { formatPrice } from '@test-support/toolshop/support/money';

test.describe('Comparison', { tag: '@regression' }, () => {
  // These tests start in a clean browser, without the saved session.
  test.use(anonymous);

  test(
    'two products are compared side by side with price and availability',
    { tag: '@smoke' },
    async ({ page, productListPage, productDetailPage, comparisonPage }) => {
      const selection = [products.combinationPliers, products.longNosePliers];
      await selectForComparison(productListPage, productDetailPage, selection);
      await expect(productDetailPage.comparisonBar.bar).toContainText(messages.comparison.selected(selection.length));
      await productDetailPage.comparisonBar.compareNow();
      await expect(page).toHaveURL(routes.comparison);
      await expect(comparisonPage.productNames).toHaveText(selection.map((p) => p.name));
      await expect(comparisonPage.prices).toHaveText(selection.map((p) => formatPrice(p.price)));
      await expect(comparisonPage.availability).toHaveText([
        messages.comparison.inStock,
        messages.comparison.outOfStock,
      ]);
    },
  );

  test('show differences only hides the specifications the products share', async ({
    productListPage,
    productDetailPage,
    comparisonPage,
  }) => {
    await selectForComparison(productListPage, productDetailPage, [
      products.combinationPliers,
      products.longNosePliers,
    ]);
    await productDetailPage.comparisonBar.compareNow();
    await comparisonPage.showDifferencesOnly.check();
    for (const name of comparedPliers.sameSpecifications) {
      await expect(comparisonPage.specificationRow(name)).toBeHidden();
    }
    for (const name of comparedPliers.differentSpecifications) {
      await expect(comparisonPage.specificationRow(name)).toBeVisible();
    }
  });

  test('removing a product from the comparison leaves the others', async ({
    productListPage,
    productDetailPage,
    comparisonPage,
  }) => {
    const selection = [products.combinationPliers, products.longNosePliers];
    await selectForComparison(productListPage, productDetailPage, selection);
    await productDetailPage.comparisonBar.compareNow();
    await comparisonPage.removeProduct(selection[1].name);
    await expect(comparisonPage.productNames).toHaveText([selection[0].name]);
  });

  test('clear all empties the comparison', async ({ productListPage, productDetailPage, comparisonPage }) => {
    await selectForComparison(productListPage, productDetailPage, [
      products.combinationPliers,
      products.longNosePliers,
    ]);
    await productDetailPage.comparisonBar.compareNow();
    await comparisonPage.clearAllButton.click();
    await expect(comparisonPage.emptyMessage).toContainText(messages.comparison.empty);
    await expect(comparisonPage.table).toBeHidden();
  });

  test('no more than the maximum number of products can be compared', async ({
    productListPage,
    productDetailPage,
    comparisonPage,
  }) => {
    test.slow();
    const selection = [
      products.combinationPliers,
      products.pliers,
      products.boltCutters,
      products.slipJointPliers,
      products.clawHammer,
    ];
    await selectForComparison(productListPage, productDetailPage, selection);
    await expect(productDetailPage.comparisonBar.bar).toContainText(
      messages.comparison.selected(rules.maxComparedProducts),
    );
    await productDetailPage.comparisonBar.compareNow();
    await expect(comparisonPage.productNames).toHaveCount(rules.maxComparedProducts);
  });

  test('the comparison with nothing selected explains how to add products', async ({ comparisonPage }) => {
    await comparisonPage.open();
    await expect(comparisonPage.emptyMessage).toContainText(messages.comparison.empty);
    await expect(comparisonPage.browseProductsLink).toBeVisible();
    await expect(comparisonPage.table).toBeHidden();
  });
});
