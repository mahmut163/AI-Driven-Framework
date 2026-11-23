import { BaseComponent } from '../../shared/base.component';

/** Chat assistant opened from the round button at the bottom right. */
export class ChatComponent extends BaseComponent {
  readonly toggle = this.page.getByTestId('chat-toggle');
  readonly window = this.page.getByTestId('chat-window');
  readonly closeButton = this.page.getByTestId('chat-close');
  readonly quickActions = this.page.locator('[data-test^="chat-action-"]');

  async open(): Promise<void> {
    await this.toggle.click();
  }

  async close(): Promise<void> {
    await this.closeButton.click();
  }
}
