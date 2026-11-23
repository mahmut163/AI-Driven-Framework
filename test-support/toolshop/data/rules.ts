/** Business rules. */
export const rules = {
  /** Login: the account is locked after this many wrong passwords in a row (the right password resets the count). */
  maxFailedLogins: 3,
  /** Login form: accepted password length (checked in the browser before sending). */
  loginPasswordMinLength: 3,
  loginPasswordMaxLength: 40,
  /** Cart: a cart with a rental AND a bought product gets this discount on the whole cart. */
  rentalComboDiscountPercent: 15,
  /** Cart: more than this share of the items rated CO2 A or B gives the eco discount. */
  ecoShareThreshold: 0.5,
  ecoDiscountPercent: 5,
  /** Colour of positive amounts such as the eco discount (Bootstrap text-success, #198754). */
  successColor: 'rgb(25, 135, 84)',
  ecoCo2Ratings: ['A', 'B'],
  /** Catalog: products per page of the product list. */
  productsPerPage: 9,
  /** Catalog: how a price is shown on a product card, e.g. $14.15. */
  pricePattern: /^\$\d+\.\d{2}$/,
  /** Catalog: the price filter starts at $1 - $100 (the slider goes up to $200). */
  defaultMaxPrice: 100,
  /** Catalog: the highest price the price slider can be set to. */
  priceSliderMax: 200,
  /** Catalog: search terms must have 3 to 40 characters. */
  searchMinLength: 3,
  /** Maximum number of Thor Hammers in the cart. */
  maxThorHammers: 1,
  /**
   * Invoice PDF: not made at checkout. A job runs every minute (invoice:generate) and queues the PDF; the queue
   * worker also runs every minute; the invoice page asks every 20 s and enables "Download PDF" when it is ready.
   * Worst case about 2.5 minutes (seen in a run: still NOT_INITIATED after 60 s).
   */
  invoicePdfReadyMs: 180_000,
  /** Invoice number in the confirmation text, e.g. INV-2026000091. */
  invoiceNumberPattern: /INV-\d{6,}/,
  /** Contact form: the message needs at least this many characters. */
  contactMessageMinLength: 50,
  /** Product page: the quantity field accepts 1..99. */
  minQuantity: 1,
  maxQuantity: 99,
  /** Registration: customers must be at least this old and younger than the maximum age. */
  minCustomerAge: 18,
  maxCustomerAge: 75,
  /** Registration: password rules enforced by the server (the form's hint says the same). */
  passwordMinLength: 8,
  /** Registration: longest first and last name the server accepts. */
  firstNameMaxLength: 40,
  lastNameMaxLength: 20,
  /** At most this many products can be compared at once. */
  maxComparedProducts: 4,
};
