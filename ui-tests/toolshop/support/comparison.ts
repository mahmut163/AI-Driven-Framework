import type { Product } from '@test-support/toolshop/data/catalog';
import type { ProductDetailPage } from '../pages/product-detail.page';
import type { ProductListPage } from '../pages/product-list.page';

/** Selects products for comparison the way a user does: open each product page and press Compare. */
export async function selectForComparison(
  productListPage: ProductListPage,
  productDetailPage: ProductDetailPage,
  selection: Product[],
): Promise<void> {
  for (const product of selection) {
    await productListPage.open();
    await productListPage.openProduct(product.name);
    await productDetailPage.addToComparison();
  }
}
