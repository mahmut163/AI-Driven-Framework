import type { Page } from '@playwright/test';

/**
 * Where the site keeps its browser state. Kept here only, so a change on the site is fixed in one place:
 * the session token in localStorage, the cart id and item count in sessionStorage (per browser tab).
 */
const SESSION_TOKEN_KEY = 'auth-token';
const CART_ID_KEY = 'cart_id';
const CART_QUANTITY_KEY = 'cart_quantity';

/** Puts a session token into the browser as if the site had stored it (the page must be on the site already). */
export async function plantSessionToken(page: Page, token: string): Promise<void> {
  await page.evaluate(([key, value]) => localStorage.setItem(key, value), [SESSION_TOKEN_KEY, token] as const);
}

/** Makes a cart created through the API this tab's cart (the page must be on the site already). */
export async function plantCart(page: Page, cartId: string, itemCount: number): Promise<void> {
  await page.evaluate(
    ([idKey, id, countKey, count]) => {
      sessionStorage.setItem(idKey, id);
      sessionStorage.setItem(countKey, count);
    },
    [CART_ID_KEY, cartId, CART_QUANTITY_KEY, String(itemCount)] as const,
  );
}
