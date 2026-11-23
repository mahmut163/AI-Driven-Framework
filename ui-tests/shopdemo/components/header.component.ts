import { BaseComponent } from '../../shared/base.component';

/** Top of the shop pages: logo and cart link. */
export class HeaderComponent extends BaseComponent {
  readonly cartLink = this.page.locator('#cart-link');
  readonly cartCount = this.page.getByTestId('cart-count');

  async openCart(): Promise<void> {
    await this.cartLink.click();
  }
}
