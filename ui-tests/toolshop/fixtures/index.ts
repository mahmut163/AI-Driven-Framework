import { test as base, expect, anonymous } from '../../shared/test-base';
import { LoginPage } from '../pages/login.page';
import { ProductListPage } from '../pages/product-list.page';
import { ProductDetailPage } from '../pages/product-detail.page';
import { CheckoutPage } from '../pages/checkout.page';
import { ContactPage } from '../pages/contact.page';
import { ComparisonPage } from '../pages/comparison.page';
import { CategoryPage } from '../pages/category.page';
import { RegisterPage } from '../pages/register.page';
import { AccountPage } from '../pages/account.page';
import { RentalsPage } from '../pages/rentals.page';
import { InvoicesPage } from '../pages/invoices.page';
import { ToolshopApi } from '@test-support/toolshop/api/toolshop-api';
import { buildRegistration, type Registration } from '@test-support/toolshop/data/registration';
import { products, type Product } from '@test-support/toolshop/data/catalog';
import { buildAddress, type Address } from '@test-support/toolshop/data/checkout';
import { payment, type BillingAddress, type PaymentRequest } from '@test-support/toolshop/api/payloads';
import { plantCart, plantSessionToken } from '../support/session';

/** Fixture names must match config/pages/toolshop.json (a unit test checks this). */
type PageFixtures = {
  loginPage: LoginPage;
  productListPage: ProductListPage;
  productDetailPage: ProductDetailPage;
  checkoutPage: CheckoutPage;
  contactPage: ContactPage;
  comparisonPage: ComparisonPage;
  categoryPage: CategoryPage;
  registerPage: RegisterPage;
  accountPage: AccountPage;
  rentalsPage: RentalsPage;
  invoicesPage: InvoicesPage;
};

/** Test data prepared through the API (never the subject of the test; see ui/toolshop/api/toolshop-api.ts). */
type DataFixtures = {
  api: ToolshopApi;
  /** A brand-new e2e customer registered through the API, for tests that need an account of their own. */
  newCustomer: Registration;
  /**
   * `newCustomer`, already logged in in this browser (token from the API). Only for tests whose subject is NOT the
   * login: the login module always types into the form. Orders go to this e2e account, never a demo account.
   */
  signedInCustomer: Registration;
  /** Fills this tab's cart through the API, e.g. `await seedCart([{ product: products.clawHammer, quantity: 2 }])`. */
  seedCart: (items: CartSeed[]) => Promise<void>;
  /**
   * Places an order for `newCustomer` through the API (its own cart, the default address, cash on delivery unless
   * given), for tests whose subject is what the shop shows about an order afterwards (invoices).
   */
  placedOrder: (items: CartSeed[], options?: OrderOptions) => Promise<PlacedOrder>;
};

export interface OrderOptions {
  payment?: PaymentRequest;
  address?: Address;
  /** Another account than `newCustomer` (e.g. a stranger whose invoice must stay hidden). */
  customer?: Registration;
}

/** An order placed through the API, with what the invoice must show. */
export interface PlacedOrder {
  id: string;
  invoiceNumber: string;
  /** The invoice date as the API stores it (YYYY-MM-DD...). */
  invoiceDate: string;
  subtotal: number;
  total: number;
  billing: BillingAddress;
}

export interface CartSeed {
  product: Product;
  quantity: number;
}

/** Data shared by the tests of one worker. */
type WorkerFixtures = {
  /** `products` with today's prices from the shop (read once per worker): use it wherever money is computed. */
  liveProducts: typeof products;
};

export const test = base.extend<PageFixtures & DataFixtures, WorkerFixtures>({
  liveProducts: [
    // eslint-disable-next-line no-empty-pattern -- Playwright fixtures must destructure their dependencies
    async ({}, use) => {
      const api = await ToolshopApi.create();
      const live = await api.withLivePrices(products);
      await api.dispose();
      await use(live);
    },
    { scope: 'worker' },
  ],

  loginPage: async ({ page }, use) => use(new LoginPage(page)),
  productListPage: async ({ page }, use) => use(new ProductListPage(page)),
  productDetailPage: async ({ page }, use) => use(new ProductDetailPage(page)),
  checkoutPage: async ({ page }, use) => use(new CheckoutPage(page)),
  contactPage: async ({ page }, use) => use(new ContactPage(page)),
  comparisonPage: async ({ page }, use) => use(new ComparisonPage(page)),
  categoryPage: async ({ page }, use) => use(new CategoryPage(page)),
  registerPage: async ({ page }, use) => use(new RegisterPage(page)),
  accountPage: async ({ page }, use) => use(new AccountPage(page)),
  rentalsPage: async ({ page }, use) => use(new RentalsPage(page)),
  invoicesPage: async ({ page }, use) => use(new InvoicesPage(page)),

  // eslint-disable-next-line no-empty-pattern -- Playwright fixtures must destructure their dependencies
  api: async ({}, use) => {
    const api = await ToolshopApi.create();
    await use(api);
    await api.dispose();
  },
  newCustomer: async ({ api }, use) => {
    const customer = buildRegistration();
    await api.registerCustomer(customer);
    await use(customer);
  },
  signedInCustomer: async ({ page, api, newCustomer }, use) => {
    const token = await api.loginToken(newCustomer.email, newCustomer.password);
    await new ProductListPage(page).open(); // the token belongs to the site's origin
    await plantSessionToken(page, token);
    await use(newCustomer);
  },
  seedCart: async ({ page, api }, use) => {
    await use(async (items) => {
      const cartId = await api.createCart();
      for (const { product, quantity } of items) {
        await api.addToCart(cartId, await api.productId(product.name), quantity);
      }
      if (!page.url().startsWith('http')) await new ProductListPage(page).open();
      await plantCart(
        page,
        cartId,
        items.reduce((count, item) => count + item.quantity, 0),
      );
    });
  },
  placedOrder: async ({ api, newCustomer }, use) => {
    await use(async (items, options = {}) => {
      const customer = options.customer ?? newCustomer;
      const cartId = await api.createCart();
      for (const { product, quantity } of items) {
        await api.addToCart(cartId, await api.productId(product.name), quantity);
      }
      const billing = await api.billingAddressFor(options.address ?? buildAddress());
      const token = await api.loginToken(customer.email, customer.password);
      const invoice = await api.placeOrder(token, cartId, billing, options.payment ?? payment.cashOnDelivery());
      return {
        id: invoice.id,
        invoiceNumber: invoice.invoice_number,
        invoiceDate: invoice.invoice_date,
        subtotal: invoice.subtotal,
        total: invoice.total,
        billing,
      };
    });
  },
});

export { expect, anonymous };
