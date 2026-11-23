/**
 * Expected product and coupon data (from the requirements, never copied from the app).
 * Tests compute expected amounts from these values.
 */
export interface Product {
  /** Product id used in the app's cart data (to seed the cart directly). */
  id: number;
  name: string;
  price: number;
}

export interface Coupon {
  code: string;
  rate: number;
}

export const products: Record<'headphones' | 'smartwatch' | 'powerbank', Product> = {
  headphones: { id: 1, name: 'Kablosuz Kulaklık', price: 1200 },
  smartwatch: { id: 2, name: 'Akıllı Saat', price: 2500 },
  powerbank: { id: 3, name: 'Powerbank', price: 600 },
};

export const coupons: Record<'welcome10', Coupon> = {
  welcome10: { code: 'INDIRIM10', rate: 0.1 },
};
