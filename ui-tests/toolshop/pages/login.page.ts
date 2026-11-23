import { BasePage } from '../../shared/base.page';
import { HeaderComponent } from '../components/header.component';
import type { User } from '@test-support/toolshop/data/users';

export class LoginPage extends BasePage {
  protected readonly path = '/auth/login';

  readonly header = new HeaderComponent(this.page);

  readonly heading = this.page.locator('app-login').getByRole('heading');
  readonly emailInput = this.page.getByTestId('email');
  readonly passwordInput = this.page.getByTestId('password');
  readonly loginButton = this.page.getByTestId('login-submit');
  readonly emailError = this.page.getByTestId('email-error');
  readonly passwordError = this.page.getByTestId('password-error');
  readonly loginError = this.page.getByTestId('login-error');
  /** The eye button next to the password; it has no test id or accessible name on the site. */
  readonly passwordVisibilityToggle = this.page.locator('app-password-input').getByRole('button');
  readonly registerLink = this.page.getByTestId('register-link');
  readonly forgotPasswordLink = this.page.getByTestId('forgot-password-link');

  /**
   * Opens the login form the way a user does: home page, then "Sign in". A hard load of /auth/login needs
   * the server to fall back to the SPA for deep links; the with-bugs environment answers it with 404.
   */
  async open(): Promise<void> {
    await this.goto('/');
    await this.header.signInLink.click();
    await this.page.waitForURL(/\/auth\/login/);
  }

  async login(email: string, password: string): Promise<void> {
    await this.emailInput.fill(email);
    await this.passwordInput.fill(password);
    await this.loginButton.click();
  }

  /**
   * Logs in and waits for the server's answer. Use it for repeated attempts: the error text stays on the page
   * between attempts, so waiting for the text alone would not prove that the next attempt was answered.
   */
  async attemptLogin(email: string, password: string): Promise<void> {
    const answer = this.page.waitForResponse(
      (r) => r.request().method() === 'POST' && r.url().includes('/users/login'),
    );
    await this.login(email, password);
    await answer;
  }

  async loginAs(user: User): Promise<void> {
    await this.login(user.email, user.password);
  }

  /**
   * On the shared site a demo account may have been locked by others ("Account locked, too many failed
   * attempts"). Tries the accounts in order and returns the first that can log in; if none can, says why.
   */
  async loginWithAvailableAccount(candidates: User[]): Promise<User> {
    const refused: string[] = [];
    for (const user of candidates) {
      await this.open();
      await this.loginAs(user);
      const outcome = await Promise.race([
        this.page.waitForURL(/\/account/).then(
          () => 'ok' as const,
          () => 'timeout' as const,
        ),
        this.loginError.waitFor().then(
          () => 'refused' as const,
          () => 'timeout' as const,
        ),
      ]);
      if (outcome === 'ok') return user;
      refused.push(`${user.email}: ${outcome === 'refused' ? await this.loginError.innerText() : 'no response'}`);
    }
    throw new Error(`Could not log in with any demo account:\n${refused.join('\n')}`);
  }
}
