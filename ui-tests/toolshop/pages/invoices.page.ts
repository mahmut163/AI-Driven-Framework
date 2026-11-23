import type { Download, Locator } from '@playwright/test';
import { BasePage } from '../../shared/base.page';
import { HeaderComponent } from '../components/header.component';

/** The customer's invoices (/account/invoices) and one invoice's details (/account/invoices/<id>). */
export class InvoicesPage extends BasePage {
  protected readonly path = '/account/invoices';

  readonly header = new HeaderComponent(this.page);

  // ---- List ---------------------------------------------------------------------------------------------------
  readonly title = this.page.getByTestId('page-title');
  // The table has no data-test attributes.
  readonly columnHeadings = this.page.locator('app-invoices thead th');
  readonly invoiceRows = this.page.locator('app-invoices tbody tr');

  invoiceRow(invoiceNumber: string): Locator {
    return this.invoiceRows.filter({ hasText: invoiceNumber });
  }

  async openInvoice(invoiceNumber: string): Promise<void> {
    await this.invoiceRow(invoiceNumber).getByRole('link').click();
  }

  /** Opens an invoice's details by its id, as a bookmarked or typed-in address. */
  async openDetails(invoiceId: string): Promise<void> {
    await this.goto(`${this.path}/${invoiceId}`);
  }

  // ---- Details (read-only inputs: check them with toHaveValue) ------------------------------------------------
  // Few data-test attributes here: sections and labels are found by their structure inside app-details.
  readonly details = this.page.locator('app-details');
  readonly sectionHeadings = this.details.locator('h3');
  readonly notFoundMessage = this.details.locator('p');
  readonly invoiceNumberField = this.page.getByTestId('invoice-number');
  readonly invoiceDateField = this.page.getByTestId('invoice-date');
  // Subtotal, discount and total share data-test="total"; their ids tell them apart.
  readonly subtotalField = this.page.locator('#subtotal');
  readonly discountField = this.page.locator('#additional_discount_percentage');
  readonly totalField = this.page.locator('#total');
  readonly ecoDiscountField = this.page.getByTestId('eco-discount');
  // Billing address
  readonly streetField = this.details.getByTestId('street');
  readonly postalCodeField = this.details.getByTestId('postal_code');
  readonly cityField = this.details.getByTestId('city');
  readonly stateField = this.details.getByTestId('state');
  readonly countryField = this.details.getByTestId('country');
  // Payment information: the method, then one row per payment detail (id = the detail's API key, e.g. bank_name)
  readonly paymentMethodField = this.page.getByTestId('payment-method');
  readonly paymentForm = this.details.locator('form').filter({ has: this.paymentMethodField });
  readonly paymentDetailLabels = this.paymentForm.locator('label');
  // Products
  readonly productColumnHeadings = this.details.locator('thead th');
  readonly invoiceLines = this.page.locator('app-details tbody tr');
  // Disabled until the server has generated the PDF (the page asks every 20 s).
  readonly downloadPdfButton = this.page.getByTestId('download-invoice');

  invoiceLine(productName: string): Locator {
    return this.invoiceLines.filter({ hasText: productName });
  }

  /** Cells of a product line: quantity, product, price, total. */
  lineCell(productName: string, column: 'quantity' | 'product' | 'price' | 'total'): Locator {
    const index = { quantity: 0, product: 1, price: 2, total: 3 }[column];
    return this.invoiceLine(productName).locator('td').nth(index);
  }

  /** The value of one payment detail, by its API key (bank_name, credit_card_number, cvv...). */
  paymentDetail(key: string): Locator {
    return this.paymentForm.locator(`input[id="${key}"]`);
  }

  /** The label in front of a General Information field, e.g. "Discount (15%)". */
  labelOf(field: Locator): Locator {
    return this.details.locator('.form-group.row').filter({ has: field }).locator('label');
  }

  /** Clicks "Download PDF" (once it is enabled) and returns the downloaded file. */
  async downloadPdf(): Promise<Download> {
    const download = this.page.waitForEvent('download');
    await this.downloadPdfButton.click();
    return download;
  }
}
