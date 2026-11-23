import type { Locator } from '@playwright/test';
import { BasePage } from '../../shared/base.page';
import { HeaderComponent } from '../components/header.component';

/** Rentals overview (/rentals, Categories -> Rentals): the products rented by the hour. */
export class RentalsPage extends BasePage {
  protected readonly path = '/rentals';

  readonly header = new HeaderComponent(this.page);

  readonly title = this.page.getByTestId('page-title');
  // The cards have only id-based data-test values (product-<id>); the name is the card title.
  readonly rentalCards = this.page.locator('[data-test^="product-"]');

  rental(name: string): Locator {
    return this.rentalCards.filter({ has: this.page.getByRole('heading', { name, exact: true }) });
  }

  async openRental(name: string): Promise<void> {
    await this.rental(name).click();
  }
}
