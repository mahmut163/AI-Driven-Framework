import type { Locator } from '@playwright/test';
import { BasePage } from '../../shared/base.page';
import { ComparisonBarComponent } from '../components/comparison-bar.component';
import { HeaderComponent } from '../components/header.component';
import { ToastComponent } from '../components/toast.component';

export class ProductDetailPage extends BasePage {
  // The product URL carries the product id (/product/<id>); reach the page via ProductListPage.openProduct.
  protected readonly path = '/';

  readonly header = new HeaderComponent(this.page);
  readonly toast = new ToastComponent(this.page);
  readonly comparisonBar = new ComparisonBarComponent(this.page);

  readonly productName = this.page.getByTestId('product-name');
  readonly unitPrice = this.page.getByTestId('unit-price');
  readonly description = this.page.getByTestId('product-description');
  readonly categoryBadge = this.page.locator('[aria-label="category"]');
  readonly brandBadge = this.page.locator('[aria-label="brand"]');
  readonly image = this.page.locator('img.figure-img');
  readonly co2ActiveRating = this.page.getByTestId('co2-rating-badge').locator('.co2-letter.active');
  readonly outOfStock = this.page.getByTestId('out-of-stock');

  readonly quantityInput = this.page.getByTestId('quantity');
  readonly decreaseQuantityButton = this.page.getByTestId('decrease-quantity');
  readonly increaseQuantityButton = this.page.getByTestId('increase-quantity');
  readonly addToCartButton = this.page.getByTestId('add-to-cart');
  readonly addToFavoritesButton = this.page.getByTestId('add-to-favorites');
  readonly addToCompareButton = this.page.getByTestId('add-to-compare');

  readonly specificationRows = this.page.getByTestId('spec-row');
  readonly relatedTitle = this.page.getByRole('heading', { name: 'Related products' });
  // Related product cards have no data-test attribute.
  readonly relatedProductNames = this.page.locator('a.card .card-title');

  async openById(id: string): Promise<void> {
    await this.goto(`/product/${id}`);
  }

  async addToCart(quantity = 1): Promise<void> {
    await this.quantityInput.fill(String(quantity));
    await this.addToCartButton.click();
  }

  /** A rental has no quantity field: the duration slider starts at one hour; the user just adds it. */
  async rent(): Promise<void> {
    await this.addToCartButton.click();
  }

  /** Types a quantity and leaves the field, as a user does. */
  async typeQuantity(quantity: number): Promise<void> {
    await this.quantityInput.fill(String(quantity));
    await this.quantityInput.blur();
  }

  async addToComparison(): Promise<void> {
    await this.addToCompareButton.click();
  }

  specificationValue(name: string): Locator {
    return this.specificationRows
      .filter({ has: this.page.getByTestId('spec-name').getByText(name, { exact: true }) })
      .getByTestId('spec-value');
  }

  async openRelated(name: string): Promise<void> {
    await this.page
      .locator('a.card')
      .filter({ has: this.page.getByText(name, { exact: true }) })
      .click();
  }
}
