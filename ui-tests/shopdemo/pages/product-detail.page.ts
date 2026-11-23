import { BasePage } from '../../shared/base.page';
import { HeaderComponent } from '../components/header.component';

export class ProductDetailPage extends BasePage {
  protected readonly path = '/product/';

  readonly header = new HeaderComponent(this.page);

  readonly quantityInput = this.page.locator('#qty');
  readonly addToCartButton = this.page.locator('#add-to-cart');
  readonly addedToast = this.page.getByTestId('cart-toast');

  async addToCart(quantity: number): Promise<void> {
    await this.quantityInput.fill(String(quantity));
    await this.addToCartButton.click();
  }
}
