import { test, expect, anonymous } from '../fixtures';
import { products, searchTerms, catalog } from '@test-support/toolshop/data/catalog';
import { isAscending, isDescending } from '@test-support/toolshop/support/order';
import { knownBugs } from '@test-support/toolshop/data/known-bugs';
import { rules } from '@test-support/toolshop/data/rules';
import { messages } from '@test-support/toolshop/data/messages';
import { formatPrice } from '@test-support/toolshop/support/money';

test.describe('Catalog', { tag: '@regression' }, () => {
  // These tests start in a clean browser, without the saved session.
  test.use(anonymous);

  test('the product list shows a page of nine products with name and price', async ({ productListPage }) => {
    await productListPage.open();
    await expect(productListPage.productCards).toHaveCount(rules.productsPerPage);
    await expect(productListPage.productNames).toHaveCount(rules.productsPerPage);
    await expect(productListPage.productPrices).toHaveText(Array(rules.productsPerPage).fill(rules.pricePattern));
  });

  test('the products are spread over pages and the next page shows other products', async ({
    productListPage,
    api,
  }) => {
    await productListPage.open();
    const pages = Math.ceil((await api.listing()).length / rules.productsPerPage);
    await expect(productListPage.pageButton(pages)).toBeVisible();
    await expect(productListPage.pageButton(pages + 1)).toBeHidden();
    const firstPage = await productListPage.listedNames();
    await productListPage.goToNextPage();
    await expect(productListPage.productNames.first()).not.toHaveText(firstPage[0]);
    expect(await productListPage.listedNames()).not.toEqual(firstPage);
  });

  test('going to the previous page shows the first page again', async ({ productListPage }) => {
    await productListPage.open();
    const firstPage = await productListPage.listedNames();
    await productListPage.goToPage(2);
    await expect(productListPage.productNames.first()).not.toHaveText(firstPage[0]);
    await productListPage.goToPreviousPage();
    await expect(productListPage.productNames).toHaveText(firstPage);
  });

  test('sorting by name A to Z orders the products alphabetically', async ({ productListPage }) => {
    await productListPage.open();
    await productListPage.sortBy(messages.catalog.sort.nameAscending);
    await expect.poll(async () => isAscending(await productListPage.listedNames())).toBe(true);
  });

  test('sorting by name Z to A orders the products in reverse alphabetical order', async ({ productListPage }) => {
    await productListPage.open();
    await productListPage.sortBy(messages.catalog.sort.nameDescending);
    await expect.poll(async () => isDescending(await productListPage.listedNames())).toBe(true);
  });

  test('sorting by price low to high orders the prices ascending', async ({ productListPage }) => {
    await productListPage.open();
    await productListPage.sortBy(messages.catalog.sort.priceLowToHigh);
    await expect.poll(async () => isAscending(await productListPage.listedPrices())).toBe(true);
  });

  test('sorting by price high to low orders the prices descending', async ({ productListPage }) => {
    await productListPage.open();
    await productListPage.sortBy(messages.catalog.sort.priceHighToLow);
    await expect.poll(async () => isDescending(await productListPage.listedPrices())).toBe(true);
  });

  test('the sort order is kept on the next page', async ({ productListPage }) => {
    await productListPage.open();
    await productListPage.sortBy(messages.catalog.sort.priceLowToHigh);
    await expect.poll(async () => isAscending(await productListPage.listedPrices())).toBe(true);
    const lastPriceOnFirstPage = (await productListPage.listedPrices()).at(-1) ?? 0;
    await productListPage.goToNextPage();
    await expect.poll(async () => isAscending(await productListPage.listedPrices())).toBe(true);
    expect((await productListPage.listedPrices())[0]).toBeGreaterThanOrEqual(lastPriceOnFirstPage);
  });

  test('a search shows the searched term and how many products were found', async ({ productListPage, api }) => {
    await productListPage.open();
    const found = await api.searchNames(searchTerms.pliers);
    await productListPage.searchAndWait(searchTerms.pliers);
    await expect(productListPage.searchCaption).toHaveText(messages.catalog.searchedFor(searchTerms.pliers));
    await expect(productListPage.searchResultCount).toHaveText(
      messages.catalog.resultCount(found.length, searchTerms.pliers),
    );
    await expect(productListPage.productNames).toHaveText(found);
  });

  test('searching is not case sensitive', async ({ productListPage, api }) => {
    await productListPage.open();
    await productListPage.searchAndWait(searchTerms.pliers.toUpperCase());
    await expect(productListPage.productNames).toHaveText(await api.searchNames(searchTerms.pliers));
  });

  test('a search without a match says that no products were found', async ({ productListPage }) => {
    await productListPage.open();
    await productListPage.searchAndWait(searchTerms.noMatch);
    await expect(productListPage.noResults).toHaveText(messages.catalog.noResults);
    await expect(productListPage.searchResultCount).toHaveText(messages.catalog.resultCount(0, searchTerms.noMatch));
    await expect(productListPage.productCards).toHaveCount(0);
  });

  test('a search term shorter than the minimum is not searched', async ({ productListPage }) => {
    await productListPage.open();
    const before = await productListPage.listedNames();
    await productListPage.search(searchTerms.tooShort);
    await expect(productListPage.searchCaption).toBeHidden();
    await expect(productListPage.productNames).toHaveText(before);
  });

  test('clearing the search shows the full product list again', async ({ productListPage, api }) => {
    await productListPage.open();
    await productListPage.searchAndWait(searchTerms.pliers);
    await expect(productListPage.productNames).toHaveText(await api.searchNames(searchTerms.pliers));
    await productListPage.clearSearch();
    await expect(productListPage.searchCaption).toBeHidden();
    await expect(productListPage.productCards).toHaveCount(rules.productsPerPage);
    await expect(productListPage.pagination).toBeVisible();
  });

  test('filtering by a subcategory shows exactly its products', async ({ productListPage, api }) => {
    await productListPage.open();
    const pliers = await api.listing({ category: catalog.pliersCategory.label });
    await productListPage.toggleFilter(catalog.pliersCategory.label);
    await expect(productListPage.productNames).toHaveText(pliers.map((p) => p.name));
  });

  test('selecting a main category selects all of its subcategories', async ({ productListPage }) => {
    await productListPage.open();
    await productListPage.toggleFilter(catalog.handTools.label);
    for (const subcategory of catalog.handTools.subcategories) {
      await expect(productListPage.filter(subcategory), subcategory).toBeChecked();
    }
  });

  test('filtering by a brand shows only the products of that brand', async ({ productListPage, api }) => {
    await productListPage.open();
    const brandProducts = (await api.listing({ brand: catalog.smallBrand.label })).length;
    await productListPage.toggleFilter(catalog.smallBrand.label);
    await expect(productListPage.productCards).toHaveCount(Math.min(brandProducts, rules.productsPerPage));
    await expect(productListPage.pagination).toBeVisible({ visible: brandProducts > rules.productsPerPage });
  });

  test('unticking a filter shows the full product list again', async ({ productListPage, api }) => {
    await productListPage.open();
    const before = await productListPage.listedNames();
    const pliers = await api.listing({ category: catalog.pliersCategory.label });
    await productListPage.toggleFilter(catalog.pliersCategory.label);
    await expect(productListPage.productNames).toHaveText(pliers.map((p) => p.name));
    await productListPage.toggleFilter(catalog.pliersCategory.label);
    await expect(productListPage.productNames).toHaveText(before);
    await expect(productListPage.pagination).toBeVisible();
  });

  test('the eco-friendly filter shows only products with the eco badge', async ({ productListPage }) => {
    await productListPage.open();
    await productListPage.toggleFilter(catalog.ecoFilterLabel);
    const cards = await productListPage.productCards.count();
    expect(cards).toBeGreaterThan(0);
    await expect(productListPage.ecoBadges).toHaveCount(cards);
  });

  test('every product card shows its CO2 rating', async ({ productListPage }) => {
    await productListPage.open();
    await expect(productListPage.productCards).toHaveCount(rules.productsPerPage);
    await expect(productListPage.co2Ratings).toHaveCount(rules.productsPerPage);
  });

  test('out of stock products are marked in the list', async ({ productListPage, api }) => {
    // Stock from the shop today: visitors of the shared site change it, so no fixed products here.
    const listed = await api.listing();
    const soldOut = listed.find((p) => !p.inStock);
    const available = listed.find((p) => p.inStock);
    expect(soldOut, 'an out-of-stock product in the list').toBeDefined();
    await productListPage.open();
    await productListPage.searchAndWait(soldOut!.name);
    await expect(productListPage.outOfStockLabel(soldOut!.name)).toHaveText(messages.catalog.outOfStock);
    await productListPage.searchAndWait(available!.name);
    await expect(productListPage.product(available!.name)).toBeVisible();
    await expect(productListPage.outOfStockLabel(available!.name)).toBeHidden();
  });

  test('by default only products up to the default maximum price are listed', async ({ productListPage }) => {
    await productListPage.open();
    await productListPage.sortBy(messages.catalog.sort.priceHighToLow);
    await expect.poll(async () => isDescending(await productListPage.listedPrices())).toBe(true);
    expect((await productListPage.listedPrices())[0]).toBeLessThanOrEqual(rules.defaultMaxPrice);
  });

  test('raising the maximum price lists the more expensive products too', async ({ productListPage, api }) => {
    await productListPage.open();
    await productListPage.raiseMaxPriceToLimit();
    await productListPage.sortBy(messages.catalog.sort.priceHighToLow);
    const [mostExpensive] = await api.listing({ maxPrice: rules.priceSliderMax, sort: 'price,desc' });
    expect(mostExpensive.price).toBeGreaterThan(rules.defaultMaxPrice);
    await expect(productListPage.productNames.first()).toHaveText(mostExpensive.name);
    await expect(productListPage.productPrices.first()).toHaveText(formatPrice(mostExpensive.price));
  });

  test('sorting by CO2 rating orders the ratings both ways, and the sort list has its six options', async ({
    productListPage,
    api,
  }) => {
    await productListPage.open();
    await expect(productListPage.sortOptions).toHaveText(Object.values(messages.catalog.sort));
    for (const [label, sort] of [
      [messages.catalog.sort.co2Ascending, 'co2_rating,asc'],
      [messages.catalog.sort.co2Descending, 'co2_rating,desc'],
    ] as const) {
      // Oracle: the ratings of the first page as the shop sorts them (ties may come in any order, ratings may not).
      const expected = (await api.listing({ sort })).slice(0, rules.productsPerPage).map((p) => p.co2Rating);
      await productListPage.sortBy(label);
      await expect.poll(() => productListPage.listedCo2Ratings(), label).toEqual(expected);
    }
  });

  test('every product card highlights the CO2 rating the shop holds for it', async ({ productListPage, api }) => {
    const ratings = new Map((await api.listing()).map((p) => [p.name, p.co2Rating]));
    await productListPage.open();
    for (const name of await productListPage.listedNames()) {
      await expect(productListPage.co2RatingOf(name), name).toHaveText(ratings.get(name)!);
    }
  });

  test('a page number opens that page and the arrows stop at the first and the last page', async ({
    productListPage,
    api,
  }) => {
    const listed = await api.listing();
    const lastPage = Math.ceil(listed.length / rules.productsPerPage);
    await productListPage.open();
    await expect(productListPage.pageNumberButtons).toHaveCount(lastPage);
    await expect(productListPage.currentPage).toHaveText('1');
    // On the first page the back arrow is switched off (its list item is 'disabled' and takes the click).
    await expect(productListPage.previousPageItem).toHaveClass(/\bdisabled\b/);
    await productListPage.goToPage(lastPage);
    await expect(productListPage.currentPage).toHaveText(String(lastPage));
    await expect(productListPage.productCards).toHaveCount(listed.length - (lastPage - 1) * rules.productsPerPage);
    // On the last page the next arrow is switched off.
    await expect(productListPage.nextPageItem).toHaveClass(/\bdisabled\b/);
  });

  test('a category and a brand together show only products of both', async ({ productListPage, api }) => {
    // A brand that has products in the category today (visitors of the shared site change both).
    const category = catalog.pliersCategory.label;
    const [{ brand }] = await api.listing({ category });
    const expected = await api.listing({ category, brand });
    await productListPage.open();
    await productListPage.toggleFilter(category);
    await productListPage.toggleFilter(brand);
    await expect(productListPage.productNames).toHaveText(expected.slice(0, rules.productsPerPage).map((p) => p.name));
  });

  test('raising the minimum price hides the cheaper products and shows the new minimum', async ({
    productListPage,
    api,
  }) => {
    await productListPage.open();
    const minimum = await productListPage.raiseMinPrice();
    expect(minimum).toBeGreaterThan(1);
    await expect(productListPage.minPriceLabel).toHaveText(String(minimum));
    await productListPage.sortBy(messages.catalog.sort.priceLowToHigh);
    const [cheapest] = await api.listing({ minPrice: minimum, sort: 'price,asc' });
    await expect(productListPage.productNames.first()).toHaveText(cheapest.name);
    expect(Math.min(...(await productListPage.listedPrices()))).toBeGreaterThanOrEqual(minimum);
  });

  test('the price range handles are named for screen readers', async ({ productListPage }) => {
    test.fail(true, knownBugs.priceHandlesUnnamed);
    await productListPage.open();
    await expect(productListPage.minPriceHandle).toHaveAccessibleName(/price/i);
    await expect(productListPage.maxPriceHandle).toHaveAccessibleName(/price/i);
  });
});
