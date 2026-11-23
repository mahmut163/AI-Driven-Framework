import type { BankTransfer, CreditCard, GiftCard } from '../data/checkout';

/** Payment method values of the API (the checkout's options send these). */
export const paymentMethodValues = {
  bankTransfer: 'bank-transfer',
  cashOnDelivery: 'cash-on-delivery',
  creditCard: 'credit-card',
  buyNowPayLater: 'buy-now-pay-later',
  giftCard: 'gift-card',
};

/**
 * Request bodies of the payment endpoints, built from the same test data the UI tests type into the checkout
 * (test-support/toolshop/data/checkout.ts), so the API tests and the UI tests' order set-up send the same values.
 */
export type PaymentRequest = { payment_method: string; payment_details: Record<string, unknown> };

export const payment = {
  cashOnDelivery: (): PaymentRequest => ({ payment_method: paymentMethodValues.cashOnDelivery, payment_details: {} }),
  bankTransfer: (bank: BankTransfer): PaymentRequest => ({
    payment_method: paymentMethodValues.bankTransfer,
    payment_details: { bank_name: bank.bankName, account_name: bank.accountName, account_number: bank.accountNumber },
  }),
  creditCard: (card: CreditCard): PaymentRequest => ({
    payment_method: paymentMethodValues.creditCard,
    payment_details: {
      credit_card_number: card.number,
      expiration_date: card.expiry,
      cvv: card.cvv,
      card_holder_name: card.holder,
    },
  }),
  buyNowPayLater: (monthlyInstalments?: number): PaymentRequest => ({
    payment_method: paymentMethodValues.buyNowPayLater,
    payment_details: monthlyInstalments === undefined ? {} : { monthly_installments: monthlyInstalments },
  }),
  giftCard: (card: GiftCard): PaymentRequest => ({
    payment_method: paymentMethodValues.giftCard,
    payment_details: { gift_card_number: card.number, validation_code: card.validationCode },
  }),
};

/** Billing fields of an order (POST /invoices). City and state come from the postcode lookup, as in the checkout. */
export type BillingAddress = { street: string; city: string; state: string; country: string; postcode: string };

export function invoiceRequest(cartId: string, billing: BillingAddress, pay: PaymentRequest): Record<string, unknown> {
  return {
    ...pay,
    cart_id: cartId,
    billing_street: billing.street,
    billing_city: billing.city,
    billing_state: billing.state,
    billing_country: billing.country,
    billing_postal_code: billing.postcode,
  };
}
