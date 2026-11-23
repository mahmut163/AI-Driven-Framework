import { BasePage } from '../../shared/base.page';
import type { User } from '@test-support/shopdemo/data/users';

export class LoginPage extends BasePage {
  protected readonly path = '/login/';

  readonly emailInput = this.page.locator('#email');
  readonly passwordInput = this.page.locator('#password');
  readonly loginButton = this.page.locator('#login-btn');
  readonly errorMessage = this.page.getByTestId('login-error');
  readonly lockWarning = this.page.getByTestId('account-locked');

  async login(email: string, password: string): Promise<void> {
    await this.emailInput.fill(email);
    await this.passwordInput.fill(password);
    await this.loginButton.click();
  }

  async loginAs(user: User): Promise<void> {
    await this.login(user.email, user.password);
  }
}
