import { BasePage } from '../../shared/base.page';
import { HeaderComponent } from '../components/header.component';
import type { Attachment, ContactMessage } from '@test-support/toolshop/data/contact';

/** Contact form: name, email, subject, message and an optional (empty .txt) attachment. */
export class ContactPage extends BasePage {
  protected readonly path = '/contact';

  readonly header = new HeaderComponent(this.page);

  readonly heading = this.page.getByRole('heading', { name: 'Contact' });
  readonly firstName = this.page.getByTestId('first-name');
  readonly lastName = this.page.getByTestId('last-name');
  readonly email = this.page.getByTestId('email');
  readonly subject = this.page.getByTestId('subject');
  readonly subjectChoices = this.subject.locator('option:not([value=""])');
  readonly message = this.page.getByTestId('message');
  readonly attachment = this.page.getByTestId('attachment');
  readonly submitButton = this.page.getByTestId('contact-submit');

  readonly firstNameError = this.page.getByTestId('first-name-error');
  readonly lastNameError = this.page.getByTestId('last-name-error');
  readonly emailError = this.page.getByTestId('email-error');
  readonly subjectError = this.page.getByTestId('subject-error');
  readonly messageError = this.page.getByTestId('message-error');
  readonly attachmentError = this.page.getByTestId('attachment-error');
  // The confirmation has no data-test attribute; it is the form's only success alert.
  readonly successMessage = this.page.locator('.alert-success');

  async fill(contact: ContactMessage): Promise<void> {
    await this.firstName.fill(contact.firstName);
    await this.lastName.fill(contact.lastName);
    await this.email.fill(contact.email);
    await this.subject.selectOption(contact.subject);
    await this.message.fill(contact.message);
    if (contact.attachment) await this.attach(contact.attachment);
  }

  async attach(file: Attachment): Promise<void> {
    await this.attachment.setInputFiles({
      name: file.name,
      mimeType: file.mimeType,
      buffer: Buffer.from(file.content),
    });
  }

  async submit(): Promise<void> {
    await this.submitButton.click();
  }

  async send(contact: ContactMessage): Promise<void> {
    await this.fill(contact);
    await this.submit();
  }
}
