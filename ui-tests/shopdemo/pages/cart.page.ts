import { BasePage } from '../../shared/base.page';
import { HeaderComponent } from '../components/header.component';

export class CartPage extends BasePage {
  protected readonly path = '/cart/';

  readonly header = new HeaderComponent(this.page);

  readonly items = this.page.getByTestId('cart-item');
  readonly couponInput = this.page.locator('#coupon');
  readonly applyCouponButton = this.page.locator('#apply-coupon');
  readonly subtotal = this.page.getByTestId('subtotal');
  readonly discount = this.page.getByTestId('discount');
  readonly total = this.page.getByTestId('total');
  readonly checkoutButton = this.page.locator('#checkout');

  async setQuantity(rowIndex: number, quantity: number): Promise<void> {
    await this.items.nth(rowIndex).getByTestId('item-qty').fill(String(quantity));
  }

  async applyCoupon(code: string): Promise<void> {
    await this.couponInput.fill(code);
    await this.applyCouponButton.click();
  }

  async proceedToCheckout(): Promise<void> {
    await this.checkoutButton.click();
  }
}
