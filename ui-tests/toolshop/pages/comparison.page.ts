import type { Locator } from '@playwright/test';
import { BasePage } from '../../shared/base.page';
import { HeaderComponent } from '../components/header.component';

/** Side-by-side comparison of the selected products (/comparison). */
export class ComparisonPage extends BasePage {
  protected readonly path = '/comparison';

  readonly header = new HeaderComponent(this.page);

  readonly title = this.page.getByTestId('comparison-title');
  readonly table = this.page.getByTestId('comparison-table');
  readonly productNames = this.table.getByTestId('product-name');
  readonly prices = this.table.getByTestId('compare-price');
  readonly availability = this.table.getByTestId('compare-stock');
  readonly showDifferencesOnly = this.page.getByTestId('show-differences');
  readonly clearAllButton = this.page.getByTestId('clear-comparison');
  readonly emptyMessage = this.page.getByTestId('comparison-empty');
  readonly browseProductsLink = this.page.getByRole('link', { name: 'Browse Products' });

  /** The table row of a specification, e.g. 'Length'. */
  specificationRow(name: string): Locator {
    return this.table.locator('tr').filter({ has: this.page.locator('td, th').getByText(name, { exact: true }) });
  }

  async removeProduct(name: string): Promise<void> {
    await this.table
      .locator('th, td')
      .filter({ has: this.page.getByTestId('product-name').getByText(name, { exact: true }) })
      .getByTestId('remove-product')
      .click();
  }
}
