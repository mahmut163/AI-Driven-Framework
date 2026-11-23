export interface CheckoutDetails {
  fullName: string;
  address: string;
  cardNumber: string;
}

const DEFAULT_CHECKOUT: CheckoutDetails = {
  fullName: 'Demo Kullanıcı',
  address: 'Kadıköy, İstanbul',
  // The common test card number of payment providers; it belongs to no real card.
  cardNumber: '4111111111111111',
};

/**
 * Test data builder: valid defaults + only the fields the test cares about.
 *   buildCheckoutDetails()                       -> valid payment details
 *   buildCheckoutDetails({ cardNumber: '' })     -> missing card number scenario
 */
export function buildCheckoutDetails(overrides: Partial<CheckoutDetails> = {}): CheckoutDetails {
  return { ...DEFAULT_CHECKOUT, ...overrides };
}
