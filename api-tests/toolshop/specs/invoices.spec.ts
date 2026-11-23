import type { APIRequestContext } from '@playwright/test';
import { test, expect, endpoints, bearer } from '../fixtures';
import { status, apiMessages } from '../api-messages';
import { invoiceRequest, payment, type BillingAddress } from '@test-support/toolshop/api/payloads';
import { buildAddress } from '@test-support/toolshop/data/checkout';
import { products, unknownProductId as unknownId } from '@test-support/toolshop/data/catalog';
import { buildRegistration } from '@test-support/toolshop/data/registration';
import { rules } from '@test-support/toolshop/data/rules';
import { roundCents } from '@test-support/toolshop/support/money';

/** The API takes the country as its ISO code (the same country the UI tests pick by name). */
const countryCode = buildRegistration().countryCode;

test.describe('Orders and invoices (API)', { tag: ['@api', '@regression'] }, () => {
  /** A valid billing address: city and state come from the postcode lookup, as the checkout fills them in. */
  async function billingAddress(api: APIRequestContext): Promise<BillingAddress> {
    const address = buildAddress();
    const response = await api.get(endpoints.postcodeLookup, {
      params: { country: countryCode, postcode: address.postalCode, house_number: address.houseNumber },
    });
    expect(response.status(), 'postcode lookup').toBe(status.ok);
    const found = await response.json();
    return {
      street: found.street || address.street,
      city: found.city,
      state: found.state,
      country: countryCode,
      postcode: address.postalCode,
    };
  }

  test(
    'a customer orders a cart and gets an invoice with the right total',
    { tag: '@smoke' },
    async ({ api, setup, customer }) => {
      const cartId = await setup.createCart();
      await setup.addToCart(cartId, await setup.productId(products.clawHammer.name), 2);
      const response = await api.post(endpoints.invoices, {
        headers: bearer(customer.token),
        data: invoiceRequest(cartId, await billingAddress(api), payment.cashOnDelivery()),
      });
      expect(response.status()).toBe(status.created);
      const invoice = await response.json();
      expect(invoice.invoice_number).toMatch(rules.invoiceNumberPattern);
      expect(invoice.total).toBeCloseTo(roundCents(products.clawHammer.price * 2), 2);
    },
  );

  test('the customer finds the new order in their invoices', async ({ api, setup, customer }) => {
    const cartId = await setup.createCart();
    await setup.addToCart(cartId, await setup.productId(products.clawHammer.name), 1);
    const created = await (
      await api.post(endpoints.invoices, {
        headers: bearer(customer.token),
        data: invoiceRequest(cartId, await billingAddress(api), payment.cashOnDelivery()),
      })
    ).json();
    const list = await api.get(endpoints.invoices, { headers: bearer(customer.token) });
    expect(list.status()).toBe(status.ok);
    expect((await list.json()).data.map((invoice: { id: string }) => invoice.id)).toEqual([created.id]);
    const one = await api.get(endpoints.invoice(created.id), { headers: bearer(customer.token) });
    expect(one.status()).toBe(status.ok);
    expect((await one.json()).invoice_number).toBe(created.invoice_number);
  });

  test('another customer cannot read the invoice (404)', async ({ api, setup, customer }) => {
    const cartId = await setup.createCart();
    await setup.addToCart(cartId, await setup.productId(products.clawHammer.name), 1);
    const created = await (
      await api.post(endpoints.invoices, {
        headers: bearer(customer.token),
        data: invoiceRequest(cartId, await billingAddress(api), payment.cashOnDelivery()),
      })
    ).json();
    const stranger = buildRegistration();
    await setup.registerCustomer(stranger);
    const strangerToken = await setup.loginToken(stranger.email, stranger.password);
    const response = await api.get(endpoints.invoice(created.id), { headers: bearer(strangerToken) });
    expect(response.status()).toBe(status.notFound);
  });

  test('an order without billing address, payment or cart names every missing field (422)', async ({
    api,
    customer,
  }) => {
    const response = await api.post(endpoints.invoices, { headers: bearer(customer.token), data: {} });
    expect(response.status()).toBe(status.unprocessable);
    expect(Object.keys(await response.json())).toEqual(
      expect.arrayContaining([
        'payment_method',
        'payment_details',
        'billing_street',
        'billing_city',
        'billing_country',
        'cart_id',
      ]),
    );
  });

  test('a city that does not belong to the postcode is refused (422)', async ({ api, setup, customer }) => {
    const cartId = await setup.createCart();
    const billing = { ...(await billingAddress(api)), city: 'e2e-not-this-city' };
    const response = await api.post(endpoints.invoices, {
      headers: bearer(customer.token),
      data: invoiceRequest(cartId, billing, payment.cashOnDelivery()),
    });
    expect(response.status()).toBe(status.unprocessable);
    expect(await response.json()).toHaveProperty('billing_country');
  });

  test('invoices without a token are refused with 401', async ({ api }) => {
    const response = await api.get(endpoints.invoices);
    expect(response.status()).toBe(status.unauthorized);
    expect((await response.json()).message).toBe(apiMessages.unauthorized);
  });

  test('an unknown invoice answers 404', async ({ api, customer }) => {
    const response = await api.get(endpoints.invoice(unknownId), { headers: bearer(customer.token) });
    expect(response.status()).toBe(status.notFound);
    expect((await response.json()).message).toBe(apiMessages.itemNotFound);
  });
});
