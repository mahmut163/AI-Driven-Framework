import type { Locator } from '@playwright/test';
import { BasePage } from '../../shared/base.page';
import { ChatComponent } from '../components/chat.component';
import { HeaderComponent } from '../components/header.component';

/** Home page: product cards, search, filters and sorting. */
export class ProductListPage extends BasePage {
  protected readonly path = '/';

  readonly header = new HeaderComponent(this.page);
  readonly chat = new ChatComponent(this.page);

  // A card's data-test value carries the product id (product-01M7...); ids can differ per environment, so
  // cards are found by name.
  readonly productCards = this.page.locator('a[data-test^="product-"]');
  readonly productNames = this.page.getByTestId('product-name');
  readonly productPrices = this.page.getByTestId('product-price');
  readonly searchInput = this.page.getByTestId('search-query');
  readonly searchButton = this.page.getByTestId('search-submit');
  readonly searchResultCount = this.page.getByTestId('search-result-count');
  readonly searchResults = this.page.getByTestId('search_completed');
  readonly searchReset = this.page.getByTestId('search-reset');
  readonly searchCaption = this.page.getByTestId('search-caption');
  readonly noResults = this.page.getByTestId('no-results');
  readonly sortSelect = this.page.getByTestId('sort');
  readonly filterPanel = this.page.locator('#filters');
  /** Upper handle of the price-range slider (the slider has no better name). */
  /** The price range handles, found by position: their accessible names are internal ids (known bug CAT-S28). */
  readonly minPriceHandle = this.filterPanel.locator('.ngx-slider-pointer-min');
  readonly maxPriceHandle = this.filterPanel.locator('.ngx-slider-pointer-max');
  /** The value shown above the lower handle. */
  readonly minPriceLabel = this.filterPanel.locator('.ngx-slider-model-value');
  /** The sort choices without the empty first option. */
  readonly sortOptions = this.sortSelect.locator('option:not([value=""])');
  readonly ecoBadges = this.page.getByTestId('eco-badge');
  readonly co2Ratings = this.page.getByTestId('co2-rating-badge');
  readonly pagination = this.page.locator('app-pagination nav');
  readonly nextPageButton = this.page.getByTestId('pagination-next');
  readonly previousPageButton = this.page.getByTestId('pagination-prev');
  readonly pageNumberButtons = this.pagination.getByRole('button', { name: /^Page-\d+$/ });
  /** The list items around the arrows: the site switches an arrow off by marking its item 'disabled'. */
  readonly previousPageItem = this.pagination.locator('li', { has: this.previousPageButton });
  readonly nextPageItem = this.pagination.locator('li', { has: this.nextPageButton });
  /** The highlighted page number. */
  readonly currentPage = this.pagination.locator('li.active');

  product(name: string): Locator {
    return this.productCards.filter({ has: this.page.getByTestId('product-name').getByText(name, { exact: true }) });
  }

  /** A filter checkbox (category, brand or eco) by its label, e.g. 'Pliers' or 'MightyCraft Hardware'. */
  filter(label: string): Locator {
    return this.filterPanel.getByLabel(label, { exact: true });
  }

  pageButton(page: number): Locator {
    return this.page.getByRole('button', { name: `Page-${page}`, exact: true });
  }

  /** The highlighted letter of a card's CO2 scale. */
  co2RatingOf(productName: string): Locator {
    return this.product(productName).locator('.co2-letter.active');
  }

  outOfStockLabel(productName: string): Locator {
    return this.product(productName).getByTestId('out-of-stock');
  }

  /** Product names in the search result (after the result list has loaded). */
  resultNames(): Locator {
    return this.searchResults.getByTestId('product-name');
  }

  /**
   * Opens the home page and waits until the first products are on the screen: reading the list right after the
   * navigation gives an empty list (caught in a run: "previous page" compared against an empty first page).
   */
  async open(): Promise<void> {
    await this.goto(this.path);
    await this.productNames.first().waitFor();
  }

  async search(term: string): Promise<void> {
    await this.searchInput.fill(term);
    await this.searchButton.click();
  }

  /** Searches and waits for the result list (search() alone is enough when the next step waits anyway). */
  async searchAndWait(term: string): Promise<void> {
    await this.searchInput.fill(term);
    await this.whileListReloads(() => this.searchButton.click());
  }

  /** Chooses a sort order by its label (e.g. 'Price (Low - High)') and waits for the sorted list. */
  async sortBy(label: string): Promise<void> {
    await this.whileListReloads(() => this.sortSelect.selectOption({ label }));
  }

  /** Ticks or unticks a filter and waits for the filtered list. */
  async toggleFilter(label: string): Promise<void> {
    await this.whileListReloads(() => this.filter(label).click());
  }

  async goToPage(page: number): Promise<void> {
    await this.whileListReloads(() => this.pageButton(page).click());
  }

  async goToNextPage(): Promise<void> {
    await this.whileListReloads(() => this.nextPageButton.click());
  }

  async goToPreviousPage(): Promise<void> {
    await this.whileListReloads(() => this.previousPageButton.click());
  }

  /** Moves the upper price handle to the slider's maximum with the keyboard, like a user would. */
  async raiseMaxPriceToLimit(): Promise<void> {
    await this.maxPriceHandle.focus();
    await this.whileListReloads(() => this.maxPriceHandle.press('End'));
  }

  /** Raises the lower price handle one big step (Page Up), like a keyboard user, and returns the new minimum. */
  async raiseMinPrice(): Promise<number> {
    await this.minPriceHandle.focus();
    await this.whileListReloads(() => this.minPriceHandle.press('PageUp'));
    return Number(await this.minPriceHandle.getAttribute('aria-valuenow'));
  }

  async clearSearch(): Promise<void> {
    await this.whileListReloads(() => this.searchReset.click());
  }

  /** Names currently listed, once the list has reloaded (for checks on the order of several cards). */
  async listedNames(): Promise<string[]> {
    return this.productNames.allTextContents().then((names) => names.map((name) => name.trim()));
  }

  /** The highlighted CO2 letter of every listed card, in list order. */
  async listedCo2Ratings(): Promise<string[]> {
    return this.productCards
      .locator('.co2-letter.active')
      .allTextContents()
      .then((letters) => letters.map((letter) => letter.trim()));
  }

  async listedPrices(): Promise<number[]> {
    return this.productPrices
      .allTextContents()
      .then((prices) => prices.map((price) => Number(price.replace(/[$,]/g, ''))));
  }

  /**
   * Runs a list action and waits until the new product list has arrived from the API. Any method but the CORS
   * preflight: the site asks for the list with GET or, since 2026-11, with the HTTP QUERY method (seen in traces).
   */
  private async whileListReloads(action: () => Promise<unknown>): Promise<void> {
    const reloaded = this.page.waitForResponse(
      (r) => r.request().method() !== 'OPTIONS' && /\/products(\?|\/search|$)/.test(r.url().split('#')[0]),
    );
    await action();
    await reloaded;
    await this.productNames.first().or(this.noResults).waitFor();
  }

  /** Searches for the product and opens its detail page (the home page is paginated, so search first). */
  async openProduct(name: string): Promise<void> {
    await this.search(name);
    await this.product(name).click();
  }
}
