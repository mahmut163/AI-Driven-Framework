import { BasePage } from '../../shared/base.page';
import { HeaderComponent } from '../components/header.component';

export class OrderConfirmationPage extends BasePage {
  protected readonly path = '/order/';

  readonly header = new HeaderComponent(this.page);

  readonly orderNumber = this.page.getByTestId('order-number');
  readonly orderTotal = this.page.getByTestId('order-total');
}
