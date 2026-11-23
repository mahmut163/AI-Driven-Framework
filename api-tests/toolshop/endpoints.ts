/** Paths of the Toolshop REST API under test (relative to settings.json -> targets.toolshop.api_url). */
export const endpoints = {
  register: 'users/register',
  login: 'users/login',
  me: 'users/me',
  products: 'products',
  product: (id: string) => `products/${id}`,
  productSearch: 'products/search',
  carts: 'carts',
  cart: (id: string) => `carts/${id}`,
  paymentCheck: 'payment/check',
  invoices: 'invoices',
  invoice: (id: string) => `invoices/${id}`,
  postcodeLookup: 'postcode-lookup',
};
