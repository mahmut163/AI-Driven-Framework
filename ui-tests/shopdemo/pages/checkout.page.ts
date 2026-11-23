import { BasePage } from '../../shared/base.page';
import { HeaderComponent } from '../components/header.component';
import type { CheckoutDetails } from '@test-support/shopdemo/data/checkout';

export class CheckoutPage extends BasePage {
  protected readonly path = '/checkout/';

  readonly header = new HeaderComponent(this.page);

  readonly fullNameInput = this.page.locator('#full-name');
  readonly addressInput = this.page.locator('#address');
  readonly cardNumberInput = this.page.locator('#card-number');
  readonly placeOrderButton = this.page.locator('#place-order');

  async placeOrder(details: CheckoutDetails): Promise<void> {
    await this.fullNameInput.fill(details.fullName);
    await this.addressInput.fill(details.address);
    await this.cardNumberInput.fill(details.cardNumber);
    await this.placeOrderButton.click();
  }
}
