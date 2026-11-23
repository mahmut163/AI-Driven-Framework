import { test, expect, endpoints } from '../fixtures';
import { status, apiMessages } from '../api-messages';
import { payment } from '@test-support/toolshop/api/payloads';

/** Instalment count the API takes for "3 Monthly Installments" (data/checkout.ts -> instalments.three). */
const monthlyInstalments = 3;
import { bankTransfers, buildCreditCard, giftCards } from '@test-support/toolshop/data/checkout';
import { knownBugs } from '@test-support/toolshop/data/known-bugs';
import { cardExpiry } from '@test-support/toolshop/support/dates';

test.describe('Payment check (API)', { tag: ['@api', '@regression'] }, () => {
  test('cash on delivery is accepted', { tag: '@smoke' }, async ({ api }) => {
    const response = await api.post(endpoints.paymentCheck, { data: payment.cashOnDelivery() });
    expect(response.status()).toBe(status.ok);
    expect((await response.json()).message).toBe(apiMessages.paymentAccepted);
  });

  test('a bank transfer is accepted', async ({ api }) => {
    const response = await api.post(endpoints.paymentCheck, { data: payment.bankTransfer(bankTransfers.valid) });
    expect(response.status()).toBe(status.ok);
    expect((await response.json()).message).toBe(apiMessages.paymentAccepted);
  });

  test('a credit card valid until next month is accepted', async ({ api }) => {
    const response = await api.post(endpoints.paymentCheck, { data: payment.creditCard(buildCreditCard()) });
    expect(response.status()).toBe(status.ok);
    expect((await response.json()).message).toBe(apiMessages.paymentAccepted);
  });

  test('buy now pay later in monthly instalments is accepted', async ({ api }) => {
    const response = await api.post(endpoints.paymentCheck, { data: payment.buyNowPayLater(monthlyInstalments) });
    expect(response.status()).toBe(status.ok);
    expect((await response.json()).message).toBe(apiMessages.paymentAccepted);
  });

  test('a gift card is accepted', async ({ api }) => {
    const response = await api.post(endpoints.paymentCheck, { data: payment.giftCard(giftCards.valid) });
    expect(response.status()).toBe(status.ok);
    expect((await response.json()).message).toBe(apiMessages.paymentAccepted);
  });

  test('bank details in the wrong format are refused field by field (422)', async ({ api }) => {
    const response = await api.post(endpoints.paymentCheck, { data: payment.bankTransfer(bankTransfers.invalid) });
    expect(response.status()).toBe(status.unprocessable);
    expect(Object.keys((await response.json()).errors).sort()).toEqual([
      'payment_details.account_name',
      'payment_details.account_number',
      'payment_details.bank_name',
    ]);
  });

  test('a credit card without details names every missing field (422)', async ({ api }) => {
    const response = await api.post(endpoints.paymentCheck, {
      data: { ...payment.creditCard(buildCreditCard()), payment_details: {} },
    });
    expect(response.status()).toBe(status.unprocessable);
    expect(Object.keys((await response.json()).errors).sort()).toEqual([
      'payment_details.card_holder_name',
      'payment_details.credit_card_number',
      'payment_details.cvv',
      'payment_details.expiration_date',
    ]);
  });

  test('a credit card that expired last month is refused (422)', async ({ api }) => {
    const response = await api.post(endpoints.paymentCheck, {
      data: payment.creditCard(buildCreditCard({ expiry: cardExpiry(-1) })),
    });
    expect(response.status()).toBe(status.unprocessable);
    expect((await response.json()).errors['payment_details.expiration_date']).toContain(
      apiMessages.expiryNotAfterToday,
    );
  });

  test('a credit card that expires at the end of this month is accepted', async ({ api }) => {
    test.fail(true, knownBugs.cardExpiringThisMonthRefused);
    const response = await api.post(endpoints.paymentCheck, {
      data: payment.creditCard(buildCreditCard({ expiry: cardExpiry(0) })),
    });
    expect(response.status()).toBe(status.ok);
  });

  test('buy now pay later without a number of instalments is refused (422)', async ({ api }) => {
    const response = await api.post(endpoints.paymentCheck, { data: payment.buyNowPayLater() });
    expect(response.status()).toBe(status.unprocessable);
    expect((await response.json()).message).toBe(apiMessages.instalmentsRequired);
  });

  test('a gift card in the wrong format is refused (422)', async ({ api }) => {
    const response = await api.post(endpoints.paymentCheck, { data: payment.giftCard(giftCards.invalid) });
    expect(response.status()).toBe(status.unprocessable);
    expect((await response.json()).errors).toHaveProperty(['payment_details.gift_card_number']);
  });

  test('an unknown payment method is refused (422)', async ({ api }) => {
    test.fail(true, knownBugs.unknownPaymentMethodAccepted);
    const response = await api.post(endpoints.paymentCheck, {
      data: { payment_method: 'e2e-unknown-method', payment_details: {} },
    });
    expect(response.status()).toBe(status.unprocessable);
  });
});
