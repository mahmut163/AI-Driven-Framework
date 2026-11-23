import type { Locator } from '@playwright/test';
import { BaseComponent } from '../../shared/base.component';

/** Top menu on every page: logo, navigation, categories, sign-in, cart and language. */
export class HeaderComponent extends BaseComponent {
  readonly logo = this.page.getByRole('link', { name: 'Practice Software Testing - Toolshop' });
  readonly menuToggle = this.page.getByRole('button', { name: 'Toggle navigation' });
  readonly homeLink = this.page.getByTestId('nav-home');
  readonly categoriesMenu = this.page.getByTestId('nav-categories');
  readonly categoryLinks = this.page.locator('[aria-label="nav-categories"] a');
  readonly contactLink = this.page.getByTestId('nav-contact');
  readonly userMenu = this.page.getByTestId('nav-menu');
  readonly signInLink = this.page.getByTestId('nav-sign-in');
  readonly signOutLink = this.page.getByTestId('nav-sign-out');
  readonly cartLink = this.page.getByTestId('nav-cart');
  readonly cartQuantity = this.page.getByTestId('cart-quantity');
  readonly languageSelect = this.page.getByTestId('language-select');
  readonly myInvoicesLink = this.page.getByTestId('nav-my-invoices');

  categoryLink(slug: string): Locator {
    return this.page.getByTestId(`nav-${slug}`);
  }

  /** Signs out from the user menu; the site reloads the page afterwards. */
  async signOut(): Promise<void> {
    await this.userMenu.click();
    await this.signOutLink.click();
  }

  async openCart(): Promise<void> {
    await this.cartLink.click();
  }

  /** User menu -> My invoices (only for a logged-in customer). */
  async openMyInvoices(): Promise<void> {
    await this.userMenu.click();
    await this.myInvoicesLink.click();
  }

  async openCategory(slug: string): Promise<void> {
    await this.categoriesMenu.click();
    await this.categoryLink(slug).click();
  }

  /** `code`: two-letter language code as in the menu, e.g. 'de'. */
  async selectLanguage(code: string): Promise<void> {
    await this.languageSelect.click();
    await this.page.getByTestId(`lang-${code}`).click();
  }
}
