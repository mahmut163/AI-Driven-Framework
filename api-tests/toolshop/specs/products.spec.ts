import { test, expect, endpoints } from '../fixtures';
import { status, apiMessages } from '../api-messages';
import { catalog, products, searchTerms, unknownProductId } from '@test-support/toolshop/data/catalog';
import { rules } from '@test-support/toolshop/data/rules';

type ProductBody = { id: string; name: string; price: number; brand: { name: string }; category: { name: string } };

test.describe('Product catalog (API)', { tag: ['@api', '@regression'] }, () => {
  test('the product list is paged with the page size of the shop', { tag: '@smoke' }, async ({ api }) => {
    const response = await api.get(endpoints.products, { params: { page: 1 } });
    expect(response.status()).toBe(status.ok);
    const page = await response.json();
    expect(page).toMatchObject({ current_page: 1, per_page: rules.productsPerPage, from: 1 });
    expect(page.data).toHaveLength(rules.productsPerPage);
    expect(page.last_page).toBe(Math.ceil(page.total / rules.productsPerPage));
  });

  test('every listed product has the fields the shop shows', async ({ api }) => {
    const page = await (await api.get(endpoints.products)).json();
    for (const product of page.data as ProductBody[]) {
      expect(product, product.name).toMatchObject({
        id: expect.any(String),
        name: expect.any(String),
        price: expect.any(Number),
        brand: { name: expect.any(String) },
        category: { name: expect.any(String) },
      });
    }
  });

  test('a page past the last one is empty, not an error', async ({ api }) => {
    const first = await (await api.get(endpoints.products)).json();
    const response = await api.get(endpoints.products, { params: { page: first.last_page + 1 } });
    expect(response.status()).toBe(status.ok);
    expect((await response.json()).data).toEqual([]);
  });

  test('searching finds every product whose name contains the term', async ({ api, setup }) => {
    const response = await api.get(endpoints.productSearch, { params: { q: searchTerms.pliers } });
    expect(response.status()).toBe(status.ok);
    const names = ((await response.json()).data as ProductBody[]).map((p) => p.name);
    // The shared site's catalog changes (other visitors add products): the oracle is the full product list.
    const all = await setup.listing({ maxPrice: rules.priceSliderMax });
    const containing = all.filter((p) => p.name.toLowerCase().includes(searchTerms.pliers)).map((p) => p.name);
    expect(names.length).toBeGreaterThan(0);
    expect(names.sort()).toEqual(containing.sort());
  });

  test('search ignores upper and lower case', async ({ api }) => {
    const lower = await (await api.get(endpoints.productSearch, { params: { q: searchTerms.pliers } })).json();
    const upper = await (
      await api.get(endpoints.productSearch, { params: { q: searchTerms.pliers.toUpperCase() } })
    ).json();
    expect(upper.total).toBe(lower.total);
  });

  test('a search without matches returns an empty list', async ({ api }) => {
    const response = await api.get(endpoints.productSearch, { params: { q: searchTerms.noMatch } });
    expect(response.status()).toBe(status.ok);
    expect((await response.json()).data).toEqual([]);
  });

  test('one product is returned with its price and specifications', async ({ api, setup }) => {
    // Oracle: the product list. Visitors of the shared site edit categories and brands, so no fixed values here.
    const listed = (await setup.listing()).find((p) => p.name === products.clawHammer.name);
    expect(listed, `${products.clawHammer.name} in the product list`).toBeDefined();
    const response = await api.get(endpoints.product(listed!.id));
    expect(response.status()).toBe(status.ok);
    const product = await response.json();
    expect(product).toMatchObject({
      id: listed!.id,
      name: listed!.name,
      price: listed!.price,
      brand: { name: expect.any(String) },
      category: { name: expect.any(String) },
    });
    expect(product.specs.length).toBeGreaterThan(0);
    for (const spec of product.specs) {
      expect(spec, 'every specification has a name and a value').toMatchObject({
        spec_name: expect.any(String),
        spec_value: expect.any(String),
      });
    }
  });

  test('an unknown product id answers 404', async ({ api }) => {
    const response = await api.get(endpoints.product(unknownProductId));
    expect(response.status()).toBe(status.notFound);
    expect((await response.json()).message).toBe(apiMessages.itemNotFound);
  });

  test('filtering by brand returns only that brand', async ({ api }) => {
    const brands: { id: string; name: string }[] = await (await api.get('brands')).json();
    const brand = brands.find((b) => b.name === catalog.smallBrand.label);
    expect(brand, `brand ${catalog.smallBrand.label}`).toBeDefined();
    const all = await (await api.get(endpoints.products)).json();
    const page = await (await api.get(endpoints.products, { params: { by_brand: brand!.id } })).json();
    // The UI's count is smaller: it also applies the default price range. The API filters by brand only.
    expect(page.total).toBeGreaterThan(0);
    expect(page.total).toBeLessThan(all.total);
    for (const product of page.data as ProductBody[]) expect(product.brand.name, product.name).toBe(brand!.name);
  });
});
