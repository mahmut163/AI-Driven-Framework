/** URL each page must end up on (relative to the environment's base URL). */
export const routes = {
  home: /\/$/,
  contact: /\/contact$/,
  login: /\/auth\/login$/,
  account: /\/account$/,
  favorites: /\/account\/favorites$/,
  invoices: /\/account\/invoices$/,
  forgotPassword: /\/auth\/forgot-password$/,
  register: /\/auth\/register$/,
  comparison: /\/comparison$/,
  category: (slug: string) => new RegExp(`/category/${slug}$`),
};

/** Entries of the Categories menu, in order. */
export const categoryMenu = ['Hand Tools', 'Power Tools', 'Other', 'Special Tools', 'Rentals'];
export const handTools = { slug: 'hand-tools', label: 'Hand Tools' };

/** Header labels per interface language. */
export const menuLabels = {
  en: { home: 'Home', categories: 'Categories', contact: 'Contact', signIn: 'Sign in', language: 'EN' },
  de: { home: 'Start', categories: 'Kategorien', contact: 'Kontakt', signIn: 'Einloggen', language: 'DE' },
};

/** Viewport where the header collapses behind the menu button. */
export const viewports = { mobile: { width: 375, height: 812 } };
