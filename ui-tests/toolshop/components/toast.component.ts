import type { Locator } from '@playwright/test';
import { BaseComponent } from '../../shared/base.component';

/** Notification in the top right (e.g. "Product added to shopping cart."). */
export class ToastComponent extends BaseComponent {
  readonly message = this.page.locator('#toast-container .toast-message');

  /** One notification among several (they stack up for a few seconds). */
  withText(text: string): Locator {
    return this.message.filter({ hasText: text });
  }
}
