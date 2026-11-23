import type { Product } from '../data/catalog';
import { request, type APIRequestContext, type APIResponse } from '@playwright/test';
import { requireEnv } from '../../shared/env';
import type { Address } from '../data/checkout';
import { rules } from '../data/rules';
import type { Registration } from '../data/registration';
import { invoiceRequest, type BillingAddress, type PaymentRequest } from './payloads';

/**
 * Toolshop's REST API as a helper of the UI tests: it prepares test data (accounts, carts...) so the slow and fragile
 * set-up steps stay out of the UI, and lets end-to-end tests read back what they stored (invoicesOf). What a UI test
 * checks is always done through the user interface. The API's own behaviour is tested in api-tests/.
 * The base URL comes from settings.json (api_url / api_environments) via playwright.config.ts.
 */
export class ToolshopApi {
  private constructor(private readonly http: APIRequestContext) {}

  static async create(): Promise<ToolshopApi> {
    return new ToolshopApi(await request.newContext({ baseURL: requireEnv('QA_API_URL') }));
  }

  async dispose(): Promise<void> {
    await this.http.dispose();
  }

  /** Registers a new customer, exactly what the registration form sends (POST /users/register). */
  async registerCustomer(customer: Registration): Promise<void> {
    const response = await this.http.post('users/register', { data: registrationPayload(customer) });
    await expectStatus(response, 201, 'POST users/register');
  }

  /** Id of a product by its exact name (ids change when the site resets its data; names do not). */
  async productId(name: string): Promise<string> {
    const response = await this.http.get('products/search', { params: { q: name } });
    await expectStatus(response, 200, 'GET products/search');
    const body = await response.json();
    const match = (body.data ?? body).find((product: { name: string }) => product.name === name);
    if (!match) throw new Error(`Test data setup failed: no product named "${name}" on the site`);
    return match.id;
  }

  /**
   * The products the shop's product list shows for a filter, in the list's order, read from the API at test time
   * (all pages). The public demo site is shared: other visitors add products and change categories, and the data
   * resets every hour, so catalog tests take their expected lists and counts from here, not from fixed seed data.
   * Same defaults as the list: price 1 to rules.defaultMaxPrice, no rentals.
   */
  async listing(filter: ListingFilter = {}): Promise<ListedProduct[]> {
    const params: Record<string, string> = {
      between: `price,${filter.minPrice ?? 1},${filter.maxPrice ?? rules.defaultMaxPrice}`,
      is_rental: 'false',
    };
    if (filter.category) params.by_category = await this.categoryId(filter.category);
    if (filter.brand) params.by_brand = await this.brandId(filter.brand);
    if (filter.sort) params.sort = filter.sort;
    const products: ListedProduct[] = [];
    for (let page = 1; ; page++) {
      const response = await this.http.get('products', { params: { ...params, page: String(page) } });
      await expectStatus(response, 200, 'GET products');
      const body = await response.json();
      type Raw = {
        id: string;
        name: string;
        price: number;
        in_stock: boolean;
        co2_rating: string;
        brand?: { name: string };
      };
      products.push(
        ...body.data.map((p: Raw) => ({
          id: p.id,
          name: p.name,
          price: p.price,
          inStock: p.in_stock,
          co2Rating: p.co2_rating,
          brand: p.brand?.name ?? '',
        })),
      );
      if (page >= body.last_page) return products;
    }
  }

  /**
   * What the shop holds for one product right now (GET /products/<id>): the oracle for product pages. Category,
   * brand and specifications are read here, not fixed in test data: visitors of the shared site edit them.
   */
  async productDetails(name: string): Promise<ProductDetails> {
    const response = await this.http.get(`products/${await this.productId(name)}`);
    await expectStatus(response, 200, 'GET products/{id}');
    const p = await response.json();
    return {
      name: p.name,
      price: p.price,
      category: p.category.name,
      brand: p.brand.name,
      co2Rating: p.co2_rating,
      specifications: (p.specs ?? []).map((s: { spec_name: string; spec_value: string; spec_unit: string | null }) => ({
        name: s.spec_name,
        // The page shows value and unit together, e.g. "200mm".
        text: `${s.spec_value}${s.spec_unit ?? ''}`,
      })),
    };
  }

  /**
   * The given products with the price the shop asks today. Visitors of the shared site edit products, so tests that
   * compute money take prices from here, not from the seed values in catalog.ts.
   */
  async withLivePrices<T extends Record<string, Product>>(catalog: T): Promise<T> {
    const entries = await Promise.all(
      Object.entries(catalog).map(async ([key, product]) => {
        const response = await this.http.get('products/search', { params: { q: product.name } });
        await expectStatus(response, 200, 'GET products/search');
        const body = await response.json();
        const found = (body.data ?? body).find((p: { name: string }) => p.name === product.name);
        if (!found) throw new Error(`Test data setup failed: no product named "${product.name}" on the site`);
        return [key, { ...product, price: found.price }] as const;
      }),
    );
    return Object.fromEntries(entries) as T;
  }

  /** Names of the products a search finds (GET /products/search), in the order of the results. */
  async searchNames(term: string): Promise<string[]> {
    const response = await this.http.get('products/search', { params: { q: term } });
    await expectStatus(response, 200, 'GET products/search');
    return (await response.json()).data.map((p: { name: string }) => p.name);
  }

  private async categoryId(name: string): Promise<string> {
    const response = await this.http.get('categories/tree');
    await expectStatus(response, 200, 'GET categories/tree');
    type Category = { id: string; name: string; sub_categories?: Category[] };
    const find = (list: Category[]): Category | undefined =>
      list.map((c) => (c.name === name ? c : find(c.sub_categories ?? []))).find(Boolean);
    const category = find(await response.json());
    if (!category) throw new Error(`Test data setup failed: no category named "${name}" on the site`);
    return category.id;
  }

  private async brandId(name: string): Promise<string> {
    const response = await this.http.get('brands');
    await expectStatus(response, 200, 'GET brands');
    const brand = (await response.json()).find((b: { name: string }) => b.name === name);
    if (!brand) throw new Error(`Test data setup failed: no brand named "${name}" on the site`);
    return brand.id;
  }

  /** A new, empty, anonymous cart (POST /carts); returns its id. */
  async createCart(): Promise<string> {
    const response = await this.http.post('carts', { data: {} });
    await expectStatus(response, 201, 'POST carts');
    return (await response.json()).id;
  }

  async addToCart(cartId: string, productId: string, quantity: number): Promise<void> {
    const response = await this.http.post(`carts/${cartId}`, { data: { product_id: productId, quantity } });
    await expectStatus(response, 200, 'POST carts/{id}');
  }

  /**
   * The billing address the checkout would send for an address: city and state come from the postcode lookup,
   * as the checkout fills them in (the server rejects a city that does not belong to the postcode).
   */
  /** What the shop's address lookup answers for a postcode and house number (the oracle for the address forms). */
  async postcodeLookup(
    countryCode: string,
    postalCode: string,
    houseNumber: string,
  ): Promise<{ street?: string; city?: string; state?: string }> {
    const response = await this.http.get('postcode-lookup', {
      params: { country: countryCode, postcode: postalCode, house_number: houseNumber },
    });
    await expectStatus(response, 200, 'GET postcode-lookup');
    return response.json();
  }

  async billingAddressFor(address: Address): Promise<BillingAddress> {
    const found = await this.postcodeLookup(address.countryCode, address.postalCode, address.houseNumber);
    return {
      street: found.street || address.street,
      city: found.city || address.city,
      state: found.state || address.state,
      country: address.countryCode,
      postcode: address.postalCode,
    };
  }

  /** Orders a cart for a logged-in customer (POST /invoices) and returns the new invoice. */
  async placeOrder(
    token: string,
    cartId: string,
    billing: BillingAddress,
    pay: PaymentRequest,
  ): Promise<PlacedInvoice> {
    const response = await this.http.post('invoices', {
      headers: { Authorization: `Bearer ${token}` },
      data: invoiceRequest(cartId, billing, pay),
    });
    await expectStatus(response, 201, 'POST invoices');
    return response.json();
  }

  /**
   * The invoices the API holds for a customer (GET /invoices), for end-to-end tests that check at the end that
   * what the screen showed was really stored. Read-only: it never prepares anything.
   */
  async invoicesOf(email: string, password: string): Promise<StoredInvoice[]> {
    const token = await this.loginToken(email, password);
    const response = await this.http.get('invoices', { headers: { Authorization: `Bearer ${token}` } });
    await expectStatus(response, 200, 'GET invoices');
    return (await response.json()).data;
  }

  /** Session token of a customer (POST /users/login), for tests whose subject is NOT the login itself. */
  async loginToken(email: string, password: string): Promise<string> {
    const response = await this.http.post('users/login', { data: { email, password } });
    await expectStatus(response, 200, 'POST users/login');
    return (await response.json()).access_token;
  }
}

/** Filter of the product list (see ToolshopApi.listing). */
export interface ListingFilter {
  /** Category or subcategory name, e.g. 'Pliers'. */
  category?: string;
  brand?: string;
  /** API sort, e.g. 'price,desc'. */
  sort?: string;
  /** Lower end of the price range (the list starts at 1). */
  minPrice?: number;
  /** Upper end of the price range (the list starts at rules.defaultMaxPrice). */
  maxPrice?: number;
}

export interface ListedProduct {
  id: string;
  name: string;
  price: number;
  inStock: boolean;
  /** A (best) to E. */
  co2Rating: string;
  brand: string;
}

/** One product as the shop holds it (see ToolshopApi.productDetails). */
export interface ProductDetails {
  name: string;
  price: number;
  category: string;
  brand: string;
  co2Rating: string;
  specifications: { name: string; text: string }[];
}

/** A new invoice as POST /invoices answers (the fields the tests use). */
export interface PlacedInvoice {
  id: string;
  invoice_number: string;
  invoice_date: string;
  subtotal: number;
  total: number;
}

/** An invoice as GET /invoices lists it (the fields the tests compare). */
export interface StoredInvoice {
  id: string;
  invoice_number: string;
  total: number;
}

/** The JSON body of POST /users/register for a registration (shared with the API tests). */
export function registrationPayload(customer: Registration): Record<string, unknown> {
  return {
    first_name: customer.firstName,
    last_name: customer.lastName,
    dob: customer.dateOfBirth,
    phone: customer.phone,
    email: customer.email,
    password: customer.password,
    address: {
      street: customer.street,
      house_number: customer.houseNumber,
      city: customer.city,
      state: customer.state,
      country: customer.countryCode,
      postal_code: customer.postalCode,
    },
  };
}

/**
 * A failed set-up step is not a product bug in the feature under test. The message starts with
 * "Test data setup failed" so qa_agents/core/failure_rules.py classifies it as test data (or environment for 5xx);
 * passwords never appear in it (only the status and the server's message).
 */
async function expectStatus(response: APIResponse, expected: number, call: string): Promise<void> {
  if (response.status() === expected) return;
  const body = (await response.text()).slice(0, 300);
  throw new Error(`Test data setup failed: ${call} answered HTTP ${response.status()} (expected ${expected}): ${body}`);
}
