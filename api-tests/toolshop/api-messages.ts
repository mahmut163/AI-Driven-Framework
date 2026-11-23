/** Status codes and messages the Toolshop API answers with (measured 2026-11-19 and read from its source). */
export const status = {
  ok: 200,
  created: 201,
  badRequest: 400,
  unauthorized: 401,
  conflict: 409,
  notFound: 404,
  unprocessable: 422,
  locked: 423,
};

export const apiMessages = {
  unauthorized: 'Unauthorized',
  invalidLoginRequest: 'Invalid login request',
  accountLocked: 'Account locked, too many failed attempts. Please contact the administrator.',
  itemNotFound: 'Requested item not found',
  cartNotFound: 'Cart not found',
  quantityTooLow: 'The quantity field must be at least 1.',
  quantityTooHigh: 'The quantity field must not be greater than 99.',
  productInvalid: 'The selected product id is invalid.',
  paymentAccepted: 'Payment was successful',
  emailTaken: 'A customer with this email address already exists.',
  passwordLeaked: 'The given password has appeared in a data leak. Please choose a different password.',
  tooYoung: 'Customer must be 18 years old.',
  tooOld: 'Customer must be younger than 75 years old.',
  expiryNotAfterToday: 'The payment details.expiration date field must be a date after today.',
  instalmentsRequired: 'The payment details.monthly installments field is required.',
};

/**
 * Two shapes of validation errors:
 * - endpoints validated by a form request (POST users/register, POST invoices) answer `{ field: [messages] }`;
 *   a request whose only problem is a duplicate (e.g. an email already registered) gets 409 instead of 422;
 * - endpoints validated inline (POST payment/check, POST invoices/guest, POST carts/{id}) answer `{ message, errors }`.
 */

/** Fields the registration endpoint names when the body is empty. */
export const requiredRegistrationFields = ['first_name', 'last_name', 'email', 'password'];
