import { Page } from '@playwright/test';

/**
 * Common base for parts repeated across pages (header, product card, menu).
 * Pages hold components as fields: `readonly header = new HeaderComponent(this.page);`
 */
export abstract class BaseComponent {
  constructor(protected readonly page: Page) {}
}
