import { readFile } from 'node:fs/promises';
import { test, expect, anonymous } from '../fixtures';
import { bankTransfers, buildCreditCard } from '@test-support/toolshop/data/checkout';
import { buildRegistration } from '@test-support/toolshop/data/registration';
import { knownBugs } from '@test-support/toolshop/data/known-bugs';
import { messages } from '@test-support/toolshop/data/messages';
import { routes } from '@test-support/toolshop/data/navigation';
import { rules } from '@test-support/toolshop/data/rules';
import { payment } from '@test-support/toolshop/api/payloads';
import {
  applyDiscount,
  formatInvoiceAmount,
  formatPrice,
  lineTotal,
  roundCents,
} from '@test-support/toolshop/support/money';

/**
 * My invoices and the invoice details: every field the customer sees about an order (coverage map:
 * test-design/toolshop/coverage/invoices.md). Orders are placed through the API for the test's own e2e customer;
 * what is checked is the screen.
 */
test.describe('Invoices', { tag: '@regression' }, () => {
  // These tests start in a clean browser, without the saved session.
  test.use(anonymous);

  test('the invoice list shows each order with its number, address, date and total', async ({
    signedInCustomer,
    placedOrder,
    invoicesPage,
    liveProducts,
  }) => {
    const order = await placedOrder([{ product: liveProducts.clawHammer, quantity: 2 }], {
      customer: signedInCustomer,
    });
    await invoicesPage.open();
    await expect(invoicesPage.title).toHaveText(messages.invoices.title);
    await expect(invoicesPage.columnHeadings).toHaveText(messages.invoices.columns);
    await expect(invoicesPage.invoiceRows).toHaveCount(1);
    const row = invoicesPage.invoiceRow(order.invoiceNumber);
    await expect(row).toContainText(order.billing.street);
    await expect(row).toContainText(order.invoiceDate.slice(0, 10));
    await expect(row).toContainText(formatPrice(lineTotal(liveProducts.clawHammer.price, 2)));
  });

  test('a customer without orders sees an empty invoice list', async ({ signedInCustomer, invoicesPage }) => {
    await invoicesPage.open();
    await expect(invoicesPage.header.userMenu).toContainText(signedInCustomer.firstName);
    await expect(invoicesPage.title).toHaveText(messages.invoices.title);
    await expect(invoicesPage.invoiceRows).toHaveCount(0);
  });

  test('the invoice details are grouped under their four section headings', async ({
    signedInCustomer,
    placedOrder,
    invoicesPage,
    liveProducts,
  }) => {
    const order = await placedOrder([{ product: liveProducts.clawHammer, quantity: 1 }], {
      customer: signedInCustomer,
    });
    await invoicesPage.openDetails(order.id);
    await expect(invoicesPage.sectionHeadings).toHaveText(messages.invoices.sections);
  });

  test('general information shows the number, date and total, and no subtotal or discount rows without a discount', async ({
    signedInCustomer,
    placedOrder,
    invoicesPage,
    liveProducts,
  }) => {
    const order = await placedOrder([{ product: liveProducts.clawHammer, quantity: 2 }], {
      customer: signedInCustomer,
    });
    const amount = lineTotal(liveProducts.clawHammer.price, 2);
    await invoicesPage.openDetails(order.id);
    await expect(invoicesPage.invoiceNumberField).toHaveValue(order.invoiceNumber);
    await expect(invoicesPage.invoiceDateField).toHaveValue(new RegExp(`^${order.invoiceDate.slice(0, 10)}`));
    await expect(invoicesPage.totalField).toHaveValue(formatInvoiceAmount(amount));
    // Without a discount the subtotal would only repeat the total, so the page leaves it out.
    await expect(invoicesPage.subtotalField).toBeHidden();
    await expect(invoicesPage.discountField).toBeHidden();
    await expect(invoicesPage.ecoDiscountField).toBeHidden();
  });

  test('the billing address is the address of the order', async ({
    signedInCustomer,
    placedOrder,
    invoicesPage,
    liveProducts,
  }) => {
    const order = await placedOrder([{ product: liveProducts.clawHammer, quantity: 1 }], {
      customer: signedInCustomer,
    });
    await invoicesPage.openDetails(order.id);
    await expect(invoicesPage.streetField).toHaveValue(order.billing.street);
    await expect(invoicesPage.postalCodeField).toHaveValue(order.billing.postcode);
    await expect(invoicesPage.cityField).toHaveValue(order.billing.city);
    await expect(invoicesPage.stateField).toHaveValue(order.billing.state);
    await expect(invoicesPage.countryField).toHaveValue(order.billing.country);
  });

  test('cash on delivery shows the payment method and no payment details', async ({
    signedInCustomer,
    placedOrder,
    invoicesPage,
    liveProducts,
  }) => {
    const order = await placedOrder([{ product: liveProducts.clawHammer, quantity: 1 }], {
      customer: signedInCustomer,
      payment: payment.cashOnDelivery(),
    });
    await invoicesPage.openDetails(order.id);
    await expect(invoicesPage.paymentMethodField).toHaveValue(messages.invoices.paymentMethods.cashOnDelivery);
    await expect(invoicesPage.paymentDetailLabels).toHaveCount(1);
  });

  test('a bank transfer shows the bank details as they were entered', async ({
    signedInCustomer,
    placedOrder,
    invoicesPage,
    liveProducts,
  }) => {
    const bank = bankTransfers.valid;
    const order = await placedOrder([{ product: liveProducts.clawHammer, quantity: 1 }], {
      customer: signedInCustomer,
      payment: payment.bankTransfer(bank),
    });
    await invoicesPage.openDetails(order.id);
    await expect(invoicesPage.paymentMethodField).toHaveValue(messages.invoices.paymentMethods.bankTransfer);
    await expect(invoicesPage.paymentDetailLabels).toHaveText(messages.invoices.bankTransferDetails);
    await expect(invoicesPage.paymentDetail('bank_name')).toHaveValue(bank.bankName);
    await expect(invoicesPage.paymentDetail('account_name')).toHaveValue(bank.accountName);
    await expect(invoicesPage.paymentDetail('account_number')).toHaveValue(bank.accountNumber);
  });

  test('a card payment shows the card holder but never the full card number or the CVV', async ({
    signedInCustomer,
    placedOrder,
    invoicesPage,
    liveProducts,
  }) => {
    test.fail(true, knownBugs.cardDetailsShownOnInvoice);
    const card = buildCreditCard();
    const order = await placedOrder([{ product: liveProducts.clawHammer, quantity: 1 }], {
      customer: signedInCustomer,
      payment: payment.creditCard(card),
    });
    await invoicesPage.openDetails(order.id);
    await expect(invoicesPage.paymentMethodField).toHaveValue(messages.invoices.paymentMethods.creditCard);
    await expect(invoicesPage.paymentDetail('card_holder_name')).toHaveValue(card.holder);
    await expect(invoicesPage.paymentDetail('cvv')).toHaveCount(0);
    await expect(invoicesPage.paymentDetail('credit_card_number')).not.toHaveValue(card.number);
  });

  test('each product line shows quantity, unit price and line total under the column headings', async ({
    signedInCustomer,
    placedOrder,
    invoicesPage,
    liveProducts,
  }) => {
    const hammer = liveProducts.clawHammer;
    const pliers = liveProducts.combinationPliers;
    const order = await placedOrder(
      [
        { product: hammer, quantity: 3 },
        { product: pliers, quantity: 1 },
      ],
      { customer: signedInCustomer },
    );
    await invoicesPage.openDetails(order.id);
    await expect(invoicesPage.productColumnHeadings).toHaveText(messages.invoices.productColumns);
    await expect(invoicesPage.invoiceLines).toHaveCount(2);
    await expect(invoicesPage.lineCell(hammer.name, 'quantity')).toHaveText('3');
    await expect(invoicesPage.lineCell(hammer.name, 'price')).toHaveText(formatPrice(hammer.price));
    await expect(invoicesPage.lineCell(hammer.name, 'total')).toHaveText(formatPrice(lineTotal(hammer.price, 3)));
    await expect(invoicesPage.lineCell(pliers.name, 'quantity')).toHaveText('1');
    await expect(invoicesPage.lineCell(pliers.name, 'total')).toHaveText(formatPrice(pliers.price));
  });

  test('a rental with a bought product shows the labelled combination discount and the rental note', async ({
    signedInCustomer,
    placedOrder,
    invoicesPage,
    liveProducts,
  }) => {
    const subtotal = roundCents(liveProducts.excavator.price + liveProducts.clawHammer.price);
    const { discount, total } = applyDiscount(subtotal, rules.rentalComboDiscountPercent);
    const order = await placedOrder(
      [
        { product: liveProducts.excavator, quantity: 1 },
        { product: liveProducts.clawHammer, quantity: 1 },
      ],
      { customer: signedInCustomer },
    );
    await invoicesPage.openDetails(order.id);
    await expect(invoicesPage.labelOf(invoicesPage.discountField)).toHaveText(
      messages.invoices.discountLabel(rules.rentalComboDiscountPercent),
    );
    await expect(invoicesPage.discountField).toHaveValue(formatInvoiceAmount(discount));
    await expect(invoicesPage.totalField).toHaveValue(formatInvoiceAmount(total));
    await expect(invoicesPage.lineCell(liveProducts.excavator.name, 'product')).toContainText(messages.cart.rentalNote);
    await expect(invoicesPage.lineCell(liveProducts.clawHammer.name, 'product')).not.toContainText(
      messages.cart.rentalNote,
    );
  });

  test('mostly eco-friendly products give the labelled eco discount, shown in green', async ({
    signedInCustomer,
    placedOrder,
    invoicesPage,
    liveProducts,
  }) => {
    // 2 of 3 items rated CO2 B: more than rules.ecoShareThreshold (half).
    const subtotal = roundCents(lineTotal(liveProducts.safetyGoggles.price, 2) + liveProducts.clawHammer.price);
    const { discount, total } = applyDiscount(subtotal, rules.ecoDiscountPercent);
    const order = await placedOrder(
      [
        { product: liveProducts.safetyGoggles, quantity: 2 },
        { product: liveProducts.clawHammer, quantity: 1 },
      ],
      { customer: signedInCustomer },
    );
    await invoicesPage.openDetails(order.id);
    await expect(invoicesPage.labelOf(invoicesPage.ecoDiscountField)).toHaveText(
      messages.invoices.ecoDiscountLabel(rules.ecoDiscountPercent),
    );
    await expect(invoicesPage.subtotalField).toHaveValue(formatInvoiceAmount(subtotal));
    await expect(invoicesPage.ecoDiscountField).toHaveValue(formatInvoiceAmount(discount));
    await expect(invoicesPage.ecoDiscountField).toHaveCSS('color', rules.successColor);
    await expect(invoicesPage.totalField).toHaveValue(formatInvoiceAmount(total));
  });

  test('another customer cannot see an invoice through its address', async ({
    signedInCustomer,
    placedOrder,
    api,
    invoicesPage,
    liveProducts,
  }) => {
    const stranger = buildRegistration();
    await api.registerCustomer(stranger);
    const strangersOrder = await placedOrder([{ product: liveProducts.clawHammer, quantity: 1 }], {
      customer: stranger,
    });
    await invoicesPage.openDetails(strangersOrder.id);
    await expect(invoicesPage.header.userMenu).toContainText(signedInCustomer.firstName);
    await expect(invoicesPage.notFoundMessage).toHaveText(messages.invoices.notFound);
    await expect(invoicesPage.invoiceNumberField).toBeHidden();
    await expect(invoicesPage.details).not.toContainText(strangersOrder.invoiceNumber);
  });

  test(
    'the invoice can be downloaded as a PDF once the shop has made it',
    { tag: '@slow' },
    async ({ signedInCustomer, placedOrder, invoicesPage, liveProducts }) => {
      test.fail(true, knownBugs.invoicePdfNeverGenerated);
      // The PDF is made by a background job up to minutes after the order (rules.invoicePdfReadyMs).
      test.setTimeout(test.info().timeout + rules.invoicePdfReadyMs);
      const order = await placedOrder([{ product: liveProducts.clawHammer, quantity: 1 }], {
        customer: signedInCustomer,
      });
      await invoicesPage.openDetails(order.id);
      await expect(invoicesPage.downloadPdfButton).toBeDisabled();
      await expect(invoicesPage.downloadPdfButton).toBeEnabled({ timeout: rules.invoicePdfReadyMs });
      const pdf = await invoicesPage.downloadPdf();
      expect(pdf.suggestedFilename()).toMatch(/\.pdf$/);
      expect((await readFile(await pdf.path())).subarray(0, 4).toString()).toBe('%PDF');
    },
  );

  test('the invoices ask for a login first', async ({ page, invoicesPage }) => {
    await invoicesPage.open();
    await expect(page).toHaveURL(routes.login);
  });
});
