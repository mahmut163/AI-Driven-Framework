import { rules } from './rules';
import { textOfLength } from '../support/text';

export interface Attachment {
  name: string;
  mimeType: string;
  content: string;
}

export interface ContactMessage {
  firstName: string;
  lastName: string;
  email: string;
  /** Option value of the subject list. */
  subject: string;
  message: string;
  attachment?: Attachment;
}

/** Subject list as the form offers it (value -> label). */
export const subjects = [
  { value: 'customer-service', label: 'Customer service' },
  { value: 'webmaster', label: 'Webmaster' },
  { value: 'return', label: 'Return' },
  { value: 'payments', label: 'Payments' },
  { value: 'warranty', label: 'Warranty' },
  { value: 'status-of-order', label: 'Status of my order' },
];

/** The form accepts only empty .txt files. */
export const attachments = {
  emptyText: { name: 'e2e-empty.txt', mimeType: 'text/plain', content: '' },
  nonEmptyText: { name: 'e2e-notes.txt', mimeType: 'text/plain', content: 'e2e attachment content' },
  emptyPdf: { name: 'e2e-empty.pdf', mimeType: 'application/pdf', content: '' },
} satisfies Record<string, Attachment>;

export const invalidEmails = { noAtSign: 'e2e-not-an-email' };

/**
 * Test data builder: a valid message from an e2e sender + only the fields the test cares about.
 * Messages are sent to the real (shared) site, so every one is recognisable as test traffic.
 *   buildContactMessage()                          -> valid message
 *   buildContactMessage({ email: 'x' })            -> invalid email scenario
 */
export function buildContactMessage(overrides: Partial<ContactMessage> = {}): ContactMessage {
  const run = Date.now();
  return {
    firstName: 'e2e',
    lastName: 'Automation',
    email: `e2e-contact-${run}@example.com`,
    subject: 'webmaster',
    message: textOfLength(rules.contactMessageMinLength + 20, `e2e automated check ${run}, please ignore. `),
    ...overrides,
  };
}
