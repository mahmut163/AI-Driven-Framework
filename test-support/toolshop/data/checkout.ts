import { cardExpiry } from '../support/dates';

export interface Address {
  /** Country label as shown in the list. */
  country: string;
  /** The same country as the ISO code the API expects. */
  countryCode: string;
  postalCode: string;
  houseNumber: string;
  street: string;
  city: string;
  state: string;
}

/**
 * Street, city and state are used only when the site cannot derive them from the postcode (CheckoutPage.enterAddress):
 * the server requires the city to match the postcode.
 */
const DEFAULT_ADDRESS: Address = {
  country: 'Austria',
  countryCode: 'AT',
  postalCode: '1010',
  houseNumber: '1',
  street: 'Teststrasse',
  city: 'Vienna',
  state: 'Vienna',
};

/**
 * Test data builder: valid defaults + only the fields the test cares about.
 *   buildAddress()                    -> a valid address
 *   buildAddress({ postalCode: '' })  -> missing postcode scenario
 */
export function buildAddress(overrides: Partial<Address> = {}): Address {
  return { ...DEFAULT_ADDRESS, ...overrides };
}

/** Payment method names as shown in the list. */
export const paymentMethods = {
  cashOnDelivery: 'Cash on Delivery',
  bankTransfer: 'Bank Transfer',
  creditCard: 'Credit Card',
  buyNowPayLater: 'Buy Now Pay Later',
  giftCard: 'Gift Card',
};

export interface BankTransfer {
  bankName: string;
  accountName: string;
  accountNumber: string;
}

export interface CreditCard {
  number: string;
  /** MM/YYYY */
  expiry: string;
  cvv: string;
  holder: string;
}

export interface GiftCard {
  number: string;
  validationCode: string;
}

/**
 * Payment details. Fake values in the formats the site accepts; the demo site takes no real payment.
 * `invalid` breaks every field's format at once (each field reports its own error).
 */
export const bankTransfers = {
  valid: { bankName: 'Test Bank', accountName: "e2e O'Neil-Test Jr.", accountNumber: '123456789' },
  invalid: { bankName: 'Bank 24', accountName: 'e2e Account!', accountNumber: '12-34' },
} satisfies Record<string, BankTransfer>;

export function buildCreditCard(overrides: Partial<CreditCard> = {}): CreditCard {
  return { number: '4111-1111-1111-1111', expiry: cardExpiry(1), cvv: '123', holder: 'Jane Tester', ...overrides };
}

export const invalidCreditCard = { number: '4111111111111111', expiry: '13/2030', cvv: '12' };

export const giftCards = {
  valid: { number: 'E2E0TEST0CARD016', validationCode: 'E2E4' },
  // The code field cuts input at 4 characters, so only a too-short code can be typed.
  invalid: { number: 'E2E-SHORT', validationCode: 'E2E' },
} satisfies Record<string, GiftCard>;

/** Instalment options as shown in the list ("3 Monthly Installments"). */
export const instalments = {
  three: '3 Monthly Installments',
  six: '6 Monthly Installments',
  nine: '9 Monthly Installments',
  twelve: '12 Monthly Installments',
};

/** The payment methods in the order the list shows them. */
export const paymentMethodList = [
  paymentMethods.bankTransfer,
  paymentMethods.cashOnDelivery,
  paymentMethods.creditCard,
  paymentMethods.buyNowPayLater,
  paymentMethods.giftCard,
];

/** Austria has 4-digit postcodes: the lookup refuses a 5-digit one with 422. */
export const postcodeOfWrongFormat = '99999';

/** A guest buyer (no account). Every call is a new e2e address on the shared site. */
export function buildGuest(): { email: string; firstName: string; lastName: string } {
  const run = `${Date.now()}${Math.floor(Math.random() * 1000)}`;
  return { email: `e2e-guest-${run}@example.com`, firstName: 'e2e', lastName: `Guest${run.slice(-6)}` };
}
