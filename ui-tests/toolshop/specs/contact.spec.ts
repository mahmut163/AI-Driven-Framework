import { test, expect, anonymous } from '../fixtures';
import { buildContactMessage, attachments, invalidEmails, subjects } from '@test-support/toolshop/data/contact';
import { textOfLength } from '@test-support/toolshop/support/text';
import { rules } from '@test-support/toolshop/data/rules';
import { messages } from '@test-support/toolshop/data/messages';

test.describe('Contact', { tag: '@regression' }, () => {
  // These tests start in a clean browser, without the saved session.
  test.use(anonymous);

  test('a complete message is sent and confirmed', { tag: '@smoke' }, async ({ contactPage }) => {
    await contactPage.open();
    await contactPage.send(buildContactMessage());
    await expect(contactPage.successMessage).toHaveText(messages.contact.sent);
    await expect(contactPage.submitButton).toBeHidden();
  });

  test('an empty .txt attachment is accepted', async ({ contactPage }) => {
    await contactPage.open();
    await contactPage.send(buildContactMessage({ attachment: attachments.emptyText }));
    await expect(contactPage.successMessage).toHaveText(messages.contact.sent);
  });

  test('the empty form shows a required error for every required field', async ({ contactPage }) => {
    await contactPage.open();
    await contactPage.submit();
    await expect(contactPage.firstNameError).toHaveText(messages.contact.firstNameRequired);
    await expect(contactPage.lastNameError).toHaveText(messages.contact.lastNameRequired);
    await expect(contactPage.emailError).toHaveText(messages.contact.emailRequired);
    await expect(contactPage.subjectError).toHaveText(messages.contact.subjectRequired);
    await expect(contactPage.messageError).toHaveText(messages.contact.messageRequired);
    await expect(contactPage.successMessage).toBeHidden();
  });

  test('an invalid email address is rejected', async ({ contactPage }) => {
    await contactPage.open();
    await contactPage.send(buildContactMessage({ email: invalidEmails.noAtSign }));
    await expect(contactPage.emailError).toHaveText(messages.contact.emailInvalid);
    await expect(contactPage.successMessage).toBeHidden();
  });

  test('a message one character shorter than the minimum is rejected', async ({ contactPage }) => {
    await contactPage.open();
    await contactPage.send(buildContactMessage({ message: textOfLength(rules.contactMessageMinLength - 1) }));
    await expect(contactPage.messageError).toHaveText(messages.contact.messageTooShort);
    await expect(contactPage.successMessage).toBeHidden();
  });

  test('a message of exactly the minimum length is accepted', async ({ contactPage }) => {
    await contactPage.open();
    await contactPage.send(buildContactMessage({ message: textOfLength(rules.contactMessageMinLength) }));
    await expect(contactPage.messageError).toBeHidden();
    await expect(contactPage.successMessage).toHaveText(messages.contact.sent);
  });

  test('an attachment that is not a .txt file is rejected', async ({ contactPage }) => {
    await contactPage.open();
    await contactPage.send(buildContactMessage({ attachment: attachments.emptyPdf }));
    await expect(contactPage.attachmentError).toHaveText(messages.contact.attachmentWrongType);
    await expect(contactPage.successMessage).toBeHidden();
  });

  test('a .txt attachment with content is rejected', async ({ contactPage }) => {
    await contactPage.open();
    await contactPage.send(buildContactMessage({ attachment: attachments.nonEmptyText }));
    await expect(contactPage.attachmentError).toHaveText(messages.contact.attachmentNotEmpty);
    await expect(contactPage.successMessage).toBeHidden();
  });

  test('the subject list offers the six support topics', async ({ contactPage }) => {
    await contactPage.open();
    await expect(contactPage.subjectChoices).toHaveText(subjects.map((s) => s.label));
  });
});
