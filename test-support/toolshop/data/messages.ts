/** Messages shown to the user and verified by tests. */
export const messages = {
  login: {
    pageTitle: 'Login',
    emailLabel: 'Email address',
    passwordLabel: 'Password',
    loginButton: 'Login',
    googleButton: 'Sign in with Google',
    invalidCredentials: 'Invalid email or password',
    emailRequired: 'Email is required',
    passwordRequired: 'Password is required',
    emailInvalid: 'Email format is invalid',
    passwordLength: 'Password length is invalid',
    accountLocked: 'Account locked, too many failed attempts. Please contact the administrator.',
  },
  cart: {
    /** Headings of the cart table; the last column (remove button) has none. */
    columns: ['Item', 'Quantity', 'Price', 'Total', ''],
    /** Hidden label of a line's quantity field, read by screen readers. */
    quantityLabel: (productName: string) => `Quantity for ${productName}`,
    productAdded: 'Product added to shopping cart.',
    thorHammerLimit: 'You can only have one Thor Hammer in the cart.',
    quantityUpdated: 'Product quantity updated.',
    productDeleted: 'Product deleted.',
    maxQuantity: 'You can order at most 99 of this product.',
    empty: 'The cart is empty. Nothing to display.',
    rentalNote: 'Item for rent, price per hour',
    subtotalLabel: 'Subtotal',
    rentalDiscountLabel: 'Discount (15%)',
    ecoDiscountLabel: 'Eco-Friendly Discount (5%)',
  },
  catalog: {
    searchedFor: (term: string) => `Searched for: ${term}`,
    resultCount: (count: number, term: string) =>
      count === 1 ? `1 product found for '${term}'` : `${count} products found for '${term}'`,
    noResults: 'There are no products found.',
    outOfStock: 'Out of stock',
    sort: {
      nameAscending: 'Name (A - Z)',
      nameDescending: 'Name (Z - A)',
      priceHighToLow: 'Price (High - Low)',
      priceLowToHigh: 'Price (Low - High)',
      co2Ascending: 'CO₂ Rating (A - E)',
      co2Descending: 'CO₂ Rating (E - A)',
    },
  },
  invoices: {
    title: 'Invoices',
    columns: ['Invoice Number', 'Billing Address', 'Invoice Date', 'Total', ''],
    sections: ['General Information', 'Billing Address', 'Payment Information', 'Products'],
    productColumns: ['Quantity', 'Product', 'Price', 'Total'],
    notFound: "This invoice doesn't exist.",
    discountLabel: (percent: number) => `Discount (${percent}%)`,
    ecoDiscountLabel: (percent: number) => `Eco-Friendly Discount (${percent}%)`,
    /**
     * Payment detail labels: the API key with spaces and capitals (bank_name -> Bank Name), in alphabetical order of
     * the keys (the page lists them with Angular's keyvalue pipe, which sorts), so not in the order of the form.
     */
    bankTransferDetails: ['Payment Method', 'Account Name', 'Account Number', 'Bank Name'],
    paymentMethods: { cashOnDelivery: 'Cash on Delivery', bankTransfer: 'Bank Transfer', creditCard: 'Credit Card' },
  },
  checkout: {
    /** The step indicator above every checkout step, in order. */
    steps: ['Cart', 'Sign in', 'Billing Address', 'Payment'],
    orderThanks: 'Thanks for your order!',
    signedIn: (firstName: string, lastName: string) =>
      `Hello ${firstName} ${lastName}, you are already logged in. You can proceed to checkout.`,
    guestProceed: (firstName: string, lastName: string, email: string) =>
      `Continuing as guest: ${firstName} ${lastName} (${email})`,
    guestEmailInvalid: 'Email format is invalid',
    /** The lookup API's 422 message, shown in the address step's lookup error box. */
    postcodeWrongFormat: 'The postal code format is not valid for the selected country.',
    guestRequired: {
      email: 'Email is required',
      firstName: 'First name is required',
      lastName: 'Last name is required',
    },
    paymentAccepted: 'Payment was successful',
    /** Part of the API's message when the card number is missing ("The payment details.credit card number ..."). */
    missingCardNumber: 'credit card number',
    paymentErrors: {
      bankName: 'Bank name can only contain letters and spaces.',
      accountName: 'Account name can contain letters, numbers, spaces, periods, apostrophes, and hyphens.',
      accountNumber: 'Account number must be numeric.',
      cardNumber: 'Invalid card number format.',
      expiryFormat: 'Invalid date format. Use MM/YYYY.',
      expiryPast: 'Expiration date must be in the future.',
      cvv: 'CVV must be 3 or 4 digits.',
      giftCardNumber: 'Please enter a valid gift card number: exactly 16 letters and/or digits.',
      giftCardCode: 'Please enter a valid validation code: exactly 4 letters and/or digits.',
    },
  },
  contact: {
    sent: 'Thanks for your message! We will contact you shortly.',
    firstNameRequired: 'First name is required',
    lastNameRequired: 'Last name is required',
    emailRequired: 'Email is required',
    subjectRequired: 'Subject is required',
    messageRequired: 'Message is required',
    emailInvalid: 'Email format is invalid',
    messageTooShort: 'Message must be minimal 50 characters',
    attachmentWrongType: 'File should have a txt extension.',
    attachmentNotEmpty: 'File should be empty.',
  },
  registration: {
    pageTitle: 'Customer registration',
    /** Field labels in form order (the required marker '*' sits in the placeholders, not in the labels). */
    labels: {
      firstName: 'First name',
      lastName: 'Last name',
      dateOfBirth: 'Date of Birth',
      country: 'Country',
      postalCode: 'Postal code',
      houseNumber: 'House number',
      street: 'Street',
      city: 'City',
      state: 'State',
      phone: 'Phone',
      email: 'Email address',
      password: 'Password',
    },
    addressHint:
      'Choose your country and enter the postal code and house number. Street, city and state will be filled in automatically.',
    /** Password strength levels, weakest first. */
    strengthLevels: ['Weak', 'Moderate', 'Strong', 'Very Strong', 'Excellent'],
    required: {
      firstName: 'First name is required',
      lastName: 'Last name is required',
      dateOfBirth: 'Date of Birth is required',
      country: 'Country is required',
      postalCode: 'Postcode is required',
      houseNumber: 'House number is required',
      street: 'Street is required',
      city: 'City is required',
      state: 'State is required',
      phone: 'Phone is required.',
      email: 'Email is required',
      password: 'Password is required',
    },
    dateOfBirthFormat: 'Please enter a valid date in YYYY-MM-DD format.',
    tooYoung: 'Customer must be 18 years old.',
    tooOld: 'Customer must be younger than 75 years old.',
    emailInvalid: 'Email format is invalid',
    emailTaken: 'A customer with this email address already exists.',
    phoneDigitsOnly: 'Only numbers are allowed.',
    /** Must name the real minimum (rules.passwordMinLength). The site says 6 today: knownBugs.passwordTooShortMessageWrong. */
    passwordTooShort: (minLength: number) => `Password must be minimal ${minLength} characters long.`,
    passwordInvalidCharacters: 'Password can not include invalid characters.',
    passwordLeaked: 'The given password has appeared in a data leak. Please choose a different password.',
    firstNameTooLong: 'The first name field must not be greater than 40 characters.',
    lastNameTooLong: 'The last name field must not be greater than 20 characters.',
    passwordHint: [
      'Be at least 8 characters long',
      'Contain both uppercase and lowercase letters',
      'Include at least one number',
      'Have at least one special symbol (e.g., @, #, $, etc.)',
    ],
  },
  product: {
    outOfStock: 'Out of stock',
    favoritesUnauthorized: 'Unauthorized, can not add product to your favorite list.',
  },
  comparison: {
    selected: (count: number) => `${count} product(s) selected`,
    empty: 'No products selected for comparison. Add products from the overview page.',
    inStock: 'In Stock',
    outOfStock: 'Out of Stock',
  },
  navigation: {
    categoryTitle: (label: string) => `Category: ${label}`,
  },
  chat: {
    actions: ['Find a product', 'Order a product', 'Checkout', 'Create support ticket'],
  },
};
