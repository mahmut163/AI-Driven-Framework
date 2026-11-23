import type { Page } from '@playwright/test';
import type { Product } from '@test-support/shopdemo/data/catalog';

export interface CartLine {
  product: Product;
  quantity: number;
}

/**
 * Prepares the cart without clicking through the UI (state seeding).
 *
 * Why: a coupon or quantity test is not about the add-to-cart button. Setting up the precondition
 * directly makes the test faster, and a bug on one screen does not needlessly break other tests.
 * The add-to-cart flow already goes through the UI in its own test and in the end-to-end order test.
 *
 * Because it writes to the app's own data (localStorage 'cart'), use it only in apps we control.
 * Depending on a third-party site's internal data format is brittle.
 */
export async function seedCart(page: Page, lines: CartLine[]): Promise<void> {
  const cart = JSON.stringify(lines.map((line) => ({ id: line.product.id, qty: line.quantity })));
  // Runs before the next page load; leaves the cart alone if it is already filled (changed inside the test).
  await page.addInitScript((value) => {
    if (!window.localStorage.getItem('cart')) {
      window.localStorage.setItem('cart', value);
    }
  }, cart);
}
