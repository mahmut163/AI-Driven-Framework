import { Page } from '@playwright/test';

/** Common base of all page objects. */
export abstract class BasePage {
  /** Relative path inside the app, e.g. '/login/'. */
  protected abstract readonly path: string;

  constructor(protected readonly page: Page) {}

  async open(): Promise<void> {
    await this.goto(this.path);
  }

  /**
   * Navigates and fails fast with a clear message when the server answers with an error page (4xx/5xx).
   * Without this, a 404 page surfaces later as "element not found" and looks like a broken locator,
   * which would trigger a wrong self-heal or a wrong bug. qa_agents/core/failure_rules.py classifies this message
   * as an environment problem.
   */
  protected async goto(path: string): Promise<void> {
    const response = await this.page.goto(path);
    if (response && response.status() >= 400) {
      throw new Error(`Navigation failed: HTTP ${response.status()} for ${response.url()}`);
    }
  }
}
