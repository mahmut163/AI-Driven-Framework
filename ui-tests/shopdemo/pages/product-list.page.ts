import type { Locator } from '@playwright/test';
import { BasePage } from '../../shared/base.page';
import { HeaderComponent } from '../components/header.component';

export class ProductListPage extends BasePage {
  protected readonly path = '/products/';

  readonly header = new HeaderComponent(this.page);

  readonly productCards = this.page.getByTestId('product-card');

  card(productName: string): Locator {
    return this.productCards.filter({ hasText: productName });
  }

  async openProduct(productName: string): Promise<void> {
    await this.card(productName).getByRole('link').click();
  }
}
