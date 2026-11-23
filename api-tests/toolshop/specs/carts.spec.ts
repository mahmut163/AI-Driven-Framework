import { test, expect, endpoints } from '../fixtures';
import { status, apiMessages } from '../api-messages';
import { products, unknownProductId, unknownProductId as unknownCartId } from '@test-support/toolshop/data/catalog';
import { rules } from '@test-support/toolshop/data/rules';

type CartBody = {
  id: string;
  additional_discount_percentage: number | null;
  cart_items: { product_id: string; quantity: number; product: { name: string } }[];
};

test.describe('Shopping cart (API)', { tag: ['@api', '@regression'] }, () => {
  test('a new cart is created empty with 201', { tag: '@smoke' }, async ({ api }) => {
    const created = await api.post(endpoints.carts, { data: {} });
    expect(created.status()).toBe(status.created);
    const { id } = await created.json();
    const cart: CartBody = await (await api.get(endpoints.cart(id))).json();
    expect(cart.id).toBe(id);
    expect(cart.cart_items).toEqual([]);
  });

  test('an added product is in the cart with its quantity', async ({ api, setup }) => {
    const cartId = await setup.createCart();
    const productId = await setup.productId(products.clawHammer.name);
    const added = await api.post(endpoints.cart(cartId), { data: { product_id: productId, quantity: 2 } });
    expect(added.status()).toBe(status.ok);
    const cart: CartBody = await (await api.get(endpoints.cart(cartId))).json();
    expect(cart.cart_items).toEqual([
      expect.objectContaining({
        product_id: productId,
        quantity: 2,
        product: expect.objectContaining({ name: products.clawHammer.name }),
      }),
    ]);
  });

  test('adding the same product again adds up the quantity', async ({ api, setup }) => {
    const cartId = await setup.createCart();
    const productId = await setup.productId(products.clawHammer.name);
    await setup.addToCart(cartId, productId, 1);
    await api.post(endpoints.cart(cartId), { data: { product_id: productId, quantity: 2 } });
    const cart: CartBody = await (await api.get(endpoints.cart(cartId))).json();
    expect(cart.cart_items).toHaveLength(1);
    expect(cart.cart_items[0].quantity).toBe(3);
  });

  test('a quantity below the minimum is refused with 422', async ({ api, setup }) => {
    const cartId = await setup.createCart();
    const response = await api.post(endpoints.cart(cartId), {
      data: { product_id: await setup.productId(products.clawHammer.name), quantity: rules.minQuantity - 1 },
    });
    expect(response.status()).toBe(status.unprocessable);
    expect((await response.json()).message).toBe(apiMessages.quantityTooLow);
  });

  test('a quantity above the maximum is refused with 422', async ({ api, setup }) => {
    const cartId = await setup.createCart();
    const response = await api.post(endpoints.cart(cartId), {
      data: { product_id: await setup.productId(products.clawHammer.name), quantity: rules.maxQuantity + 1 },
    });
    expect(response.status()).toBe(status.unprocessable);
    expect((await response.json()).message).toBe(apiMessages.quantityTooHigh);
  });

  test('an unknown product cannot be added (422)', async ({ api, setup }) => {
    const cartId = await setup.createCart();
    const response = await api.post(endpoints.cart(cartId), { data: { product_id: unknownProductId, quantity: 1 } });
    expect(response.status()).toBe(status.unprocessable);
    expect((await response.json()).message).toBe(apiMessages.productInvalid);
  });

  test('only one Thor Hammer is allowed in a cart (400)', async ({ api, setup }) => {
    const cartId = await setup.createCart();
    const thorHammer = await setup.productId(products.thorHammer.name);
    await setup.addToCart(cartId, thorHammer, rules.maxThorHammers);
    const response = await api.post(endpoints.cart(cartId), { data: { product_id: thorHammer, quantity: 1 } });
    expect(response.status()).toBe(status.badRequest);
    expect((await response.json()).message).toBe(`You can only have one ${products.thorHammer.name} in the cart.`);
  });

  test('a rental together with a bought product gives the combination discount', async ({ api, setup }) => {
    const cartId = await setup.createCart();
    await setup.addToCart(cartId, await setup.productId(products.excavator.name), 1);
    await setup.addToCart(cartId, await setup.productId(products.clawHammer.name), 1);
    const cart: CartBody = await (await api.get(endpoints.cart(cartId))).json();
    expect(cart.additional_discount_percentage).toBe(rules.rentalComboDiscountPercent);
  });

  test('a cart with only bought products gets no combination discount', async ({ api, setup }) => {
    const cartId = await setup.createCart();
    await setup.addToCart(cartId, await setup.productId(products.clawHammer.name), 1);
    const cart: CartBody = await (await api.get(endpoints.cart(cartId))).json();
    expect(cart.additional_discount_percentage).toBeNull();
  });

  test('an unknown cart answers 404', async ({ api, setup }) => {
    const read = await api.get(endpoints.cart(unknownCartId));
    expect(read.status()).toBe(status.notFound);
    const write = await api.post(endpoints.cart(unknownCartId), {
      data: { product_id: await setup.productId(products.clawHammer.name), quantity: 1 },
    });
    expect(write.status()).toBe(status.notFound);
    expect((await write.json()).message).toBe(apiMessages.cartNotFound);
  });
});
