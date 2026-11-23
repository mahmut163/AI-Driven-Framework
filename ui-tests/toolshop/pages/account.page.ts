import { BasePage } from '../../shared/base.page';
import { HeaderComponent } from '../components/header.component';

/** The customer's account area (/account and its sub pages); only for logged-in customers. */
export class AccountPage extends BasePage {
  protected readonly path = '/account';

  readonly header = new HeaderComponent(this.page);

  async openFavorites(): Promise<void> {
    await this.goto(`${this.path}/favorites`);
  }
}
