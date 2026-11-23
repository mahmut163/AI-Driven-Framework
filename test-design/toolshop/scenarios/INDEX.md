# toolshop — test scenarios

**223 scenarios** (`aqd-scenario/v1`): 125 positive, 98 negative. One scenario = one automated test with the same title. The `.json` files are the source of truth; the `.md` files are generated (`npm run scenarios`).

| ID | Story | Type | Priority | Tags | What it proves |
| --- | --- | --- | --- | --- | --- |
| [API-S01-auth-login-token](API-S01-auth-login-token.md) | api-auth | positive | P1 | @regression @api @smoke | a customer gets a bearer token for the right password |
| [API-S02-auth-login-wrong-password](API-S02-auth-login-wrong-password.md) | api-auth | negative | P1 | @regression @api @negative | a wrong password is refused with 401 |
| [API-S03-auth-login-empty](API-S03-auth-login-empty.md) | api-auth | negative | P3 | @regression @api @negative | an empty login request is refused with 401 |
| [API-S04-auth-lockout](API-S04-auth-lockout.md) | api-auth | negative | P1 | @regression @api @negative @security | three wrong passwords lock the account with 423, even for the right password |
| [API-S05-auth-no-lockout-below-limit](API-S05-auth-no-lockout-below-limit.md) | api-auth | positive | P2 | @regression @api @boundary | two wrong passwords do not lock the account |
| [API-S06-auth-me-with-token](API-S06-auth-me-with-token.md) | api-auth | positive | P1 | @regression @api | the token opens the profile of its own customer |
| [API-S07-auth-me-without-token](API-S07-auth-me-without-token.md) | api-auth | negative | P1 | @regression @api @negative @security | the profile without a token is refused with 401 |
| [API-S08-auth-me-broken-token](API-S08-auth-me-broken-token.md) | api-auth | negative | P2 | @regression @api @negative @security | the profile with a broken token is refused with 401 |
| [API-S09-registration-valid](API-S09-registration-valid.md) | api-registration | positive | P1 | @regression @api @smoke | a valid registration creates the customer with 201 |
| [API-S10-registration-empty](API-S10-registration-empty.md) | api-registration | negative | P2 | @regression @api @negative | an empty registration names every required field with 422 |
| [API-S11-registration-duplicate-email](API-S11-registration-duplicate-email.md) | api-registration | negative | P1 | @regression @api @negative | an email that is already registered is refused with 409 Conflict |
| [API-S12-registration-password-no-uppercase](API-S12-registration-password-no-uppercase.md) | api-registration | negative | P2 | @regression @api @negative | a password without an upper-case letter is refused with 422 |
| [API-S13-registration-password-no-digit](API-S13-registration-password-no-digit.md) | api-registration | negative | P2 | @regression @api @negative | a password without a digit is refused with 422 |
| [API-S14-registration-password-no-symbol](API-S14-registration-password-no-symbol.md) | api-registration | negative | P2 | @regression @api @negative | a password without a symbol is refused with 422 |
| [API-S15-registration-password-leaked](API-S15-registration-password-leaked.md) | api-registration | negative | P2 | @regression @api @negative @security | a password from a data leak is refused with 422 |
| [API-S16-registration-too-young](API-S16-registration-too-young.md) | api-registration | negative | P1 | @regression @api @negative @boundary | a customer younger than the minimum age is refused with 422 |
| [API-S17-registration-eighteenth-birthday](API-S17-registration-eighteenth-birthday.md) | api-registration | positive | P2 | @regression @api @boundary @known-bug | a customer who turns 18 today can register |
| [API-S18-registration-maximum-age](API-S18-registration-maximum-age.md) | api-registration | negative | P2 | @regression @api @negative @boundary @known-bug | a customer at the maximum age is refused with 422 |
| [API-S19-registration-last-name-too-long](API-S19-registration-last-name-too-long.md) | api-registration | negative | P3 | @regression @api @negative @boundary | a last name longer than the limit is refused with 422 |
| [API-S20-products-paging](API-S20-products-paging.md) | api-products | positive | P1 | @regression @api @smoke | the product list is paged with the page size of the shop |
| [API-S21-products-contract](API-S21-products-contract.md) | api-products | positive | P2 | @regression @api @contract | every listed product has the fields the shop shows |
| [API-S22-products-past-last-page](API-S22-products-past-last-page.md) | api-products | negative | P3 | @regression @api @negative @boundary | a page past the last one is empty, not an error |
| [API-S23-products-search](API-S23-products-search.md) | api-products | positive | P1 | @regression @api | searching finds every product whose name contains the term |
| [API-S24-products-search-case](API-S24-products-search-case.md) | api-products | positive | P2 | @regression @api | search ignores upper and lower case |
| [API-S25-products-search-no-match](API-S25-products-search-no-match.md) | api-products | negative | P3 | @regression @api @negative | a search without matches returns an empty list |
| [API-S26-products-product-detail](API-S26-products-product-detail.md) | api-products | positive | P2 | @regression @api | one product is returned with its price and specifications |
| [API-S27-products-unknown-product](API-S27-products-unknown-product.md) | api-products | negative | P2 | @regression @api @negative | an unknown product id answers 404 |
| [API-S28-products-filter-brand](API-S28-products-filter-brand.md) | api-products | positive | P2 | @regression @api | filtering by brand returns only that brand |
| [API-S29-carts-create](API-S29-carts-create.md) | api-carts | positive | P1 | @regression @api @smoke | a new cart is created empty with 201 |
| [API-S30-carts-add](API-S30-carts-add.md) | api-carts | positive | P1 | @regression @api | an added product is in the cart with its quantity |
| [API-S31-carts-same-product-twice](API-S31-carts-same-product-twice.md) | api-carts | positive | P2 | @regression @api | adding the same product again adds up the quantity |
| [API-S32-carts-quantity-min](API-S32-carts-quantity-min.md) | api-carts | negative | P2 | @regression @api @negative @boundary | a quantity below the minimum is refused with 422 |
| [API-S33-carts-quantity-max](API-S33-carts-quantity-max.md) | api-carts | negative | P2 | @regression @api @negative @boundary | a quantity above the maximum is refused with 422 |
| [API-S34-carts-unknown-product](API-S34-carts-unknown-product.md) | api-carts | negative | P2 | @regression @api @negative | an unknown product cannot be added (422) |
| [API-S35-carts-thor-hammer](API-S35-carts-thor-hammer.md) | api-carts | negative | P2 | @regression @api @negative | only one Thor Hammer is allowed in a cart (400) |
| [API-S36-carts-rental-combo](API-S36-carts-rental-combo.md) | api-carts | positive | P1 | @regression @api @discount | a rental together with a bought product gives the combination discount |
| [API-S37-carts-no-combo](API-S37-carts-no-combo.md) | api-carts | negative | P2 | @regression @api @discount | a cart with only bought products gets no combination discount |
| [API-S38-carts-unknown-cart](API-S38-carts-unknown-cart.md) | api-carts | negative | P2 | @regression @api @negative | an unknown cart answers 404 |
| [API-S39-payment-cash-on-delivery](API-S39-payment-cash-on-delivery.md) | api-payment | positive | P1 | @regression @api @smoke | cash on delivery is accepted |
| [API-S40-payment-bank-transfer](API-S40-payment-bank-transfer.md) | api-payment | positive | P2 | @regression @api | a bank transfer is accepted |
| [API-S41-payment-credit-card](API-S41-payment-credit-card.md) | api-payment | positive | P2 | @regression @api | a credit card valid until next month is accepted |
| [API-S42-payment-bnpl](API-S42-payment-bnpl.md) | api-payment | positive | P2 | @regression @api | buy now pay later in monthly instalments is accepted |
| [API-S43-payment-gift-card](API-S43-payment-gift-card.md) | api-payment | positive | P2 | @regression @api | a gift card is accepted |
| [API-S44-payment-bank-invalid](API-S44-payment-bank-invalid.md) | api-payment | negative | P2 | @regression @api @negative | bank details in the wrong format are refused field by field (422) |
| [API-S45-payment-card-empty](API-S45-payment-card-empty.md) | api-payment | negative | P2 | @regression @api @negative | a credit card without details names every missing field (422) |
| [API-S46-payment-card-expired](API-S46-payment-card-expired.md) | api-payment | negative | P1 | @regression @api @negative @boundary | a credit card that expired last month is refused (422) |
| [API-S47-payment-card-this-month](API-S47-payment-card-this-month.md) | api-payment | positive | P2 | @regression @api @boundary @known-bug | a credit card that expires at the end of this month is accepted |
| [API-S48-payment-bnpl-no-instalments](API-S48-payment-bnpl-no-instalments.md) | api-payment | negative | P2 | @regression @api @negative | buy now pay later without a number of instalments is refused (422) |
| [API-S49-payment-gift-card-invalid](API-S49-payment-gift-card-invalid.md) | api-payment | negative | P2 | @regression @api @negative | a gift card in the wrong format is refused (422) |
| [API-S50-payment-unknown-method](API-S50-payment-unknown-method.md) | api-payment | negative | P2 | @regression @api @negative @known-bug | an unknown payment method is refused (422) |
| [API-S51-invoices-order](API-S51-invoices-order.md) | api-invoices | positive | P1 | @regression @api @smoke @e2e-data | a customer orders a cart and gets an invoice with the right total |
| [API-S52-invoices-list](API-S52-invoices-list.md) | api-invoices | positive | P1 | @regression @api @e2e-data | the customer finds the new order in their invoices |
| [API-S53-invoices-other-customer](API-S53-invoices-other-customer.md) | api-invoices | negative | P1 | @regression @api @negative @security @e2e-data | another customer cannot read the invoice (404) |
| [API-S54-invoices-empty-order](API-S54-invoices-empty-order.md) | api-invoices | negative | P2 | @regression @api @negative | an order without billing address, payment or cart names every missing field (422) |
| [API-S55-invoices-wrong-city](API-S55-invoices-wrong-city.md) | api-invoices | negative | P2 | @regression @api @negative | a city that does not belong to the postcode is refused (422) |
| [API-S56-invoices-no-token](API-S56-invoices-no-token.md) | api-invoices | negative | P1 | @regression @api @negative @security | invoices without a token are refused with 401 |
| [API-S57-invoices-unknown](API-S57-invoices-unknown.md) | api-invoices | negative | P3 | @regression @api @negative | an unknown invoice answers 404 |
| [CART-S01-lines-and-total](CART-S01-lines-and-total.md) | cart | positive | P1 | @regression @cart @calculation | the cart lists every product with its price, quantity and line total |
| [CART-S02-change-quantity](CART-S02-change-quantity.md) | cart | positive | P1 | @regression @cart @calculation | changing a quantity updates the line total and the cart total |
| [CART-S03-quantity-minimum](CART-S03-quantity-minimum.md) | cart | negative | P2 | @regression @cart @negative @boundary | a quantity below the minimum is corrected to the minimum |
| [CART-S04-quantity-maximum](CART-S04-quantity-maximum.md) | cart | negative | P2 | @regression @cart @negative @boundary | a quantity above the maximum is limited to the maximum with a warning |
| [CART-S05-remove-product](CART-S05-remove-product.md) | cart | positive | P1 | @regression @cart | removing a product updates the cart total |
| [CART-S06-remove-last-product](CART-S06-remove-last-product.md) | cart | positive | P2 | @regression @cart | removing the last product leaves an empty cart |
| [CART-S07-same-product-twice](CART-S07-same-product-twice.md) | cart | positive | P2 | @regression @cart | adding the same product twice adds up in one cart line |
| [CART-S08-rental-combo-discount](CART-S08-rental-combo-discount.md) | cart | positive | P1 | @regression @cart @calculation @business-rule | a rental together with a bought product gets the rental discount |
| [CART-S09-rental-alone](CART-S09-rental-alone.md) | cart | negative | P2 | @regression @cart @business-rule @boundary | a rental alone gets no discount |
| [CART-S10-eco-discount](CART-S10-eco-discount.md) | cart | positive | P2 | @regression @cart @calculation @business-rule | more than half eco-friendly items get the eco discount |
| [CART-S11-eco-boundary](CART-S11-eco-boundary.md) | cart | negative | P2 | @regression @cart @business-rule @boundary | exactly half eco-friendly items get no eco discount |
| [CART-S12-rental-note](CART-S12-rental-note.md) | cart | positive | P3 | @regression @cart @usability | a rental in the cart says that its price is per hour |
| [CART-S13-continue-shopping](CART-S13-continue-shopping.md) | cart | positive | P3 | @regression @cart @navigation | continue shopping returns to the product list |
| [CART-S14-kept-after-reload](CART-S14-kept-after-reload.md) | cart | positive | P2 | @regression @cart @session | the cart is kept after the page is reloaded |
| [CART-S15-empty-cart](CART-S15-empty-cart.md) | cart | negative | P2 | @regression @cart @negative | an empty cart shows a message and no checkout button |
| [CART-S16-page-texts](CART-S16-page-texts.md) | cart | positive | P3 | @regression @cart @ui-text @accessibility | the cart shows the checkout steps, the column headings and a label for each quantity |
| [CART-S17-unit-price](CART-S17-unit-price.md) | cart | positive | P1 | @regression @cart @money | each cart line shows the unit price and the line total is unit price times quantity |
| [CART-S18-remove-by-keyboard](CART-S18-remove-by-keyboard.md) | cart | negative | P2 | @regression @cart @accessibility @known-bug | the remove button can be reached by keyboard and has a name |
| [CART-S19-header-counter](CART-S19-header-counter.md) | cart | positive | P2 | @regression @cart | the header cart counter follows quantity changes and removals in the cart |
| [CART-S20-eco-discount-colour](CART-S20-eco-discount-colour.md) | cart | positive | P3 | @regression @cart @visual @discount | the eco discount in the cart is shown in green |
| [CAT-S01-first-page](CAT-S01-first-page.md) | catalog | positive | P1 | @regression @catalog | the product list shows a page of nine products with name and price |
| [CAT-S02-next-page](CAT-S02-next-page.md) | catalog | positive | P1 | @regression @catalog @pagination | the products are spread over pages and the next page shows other products |
| [CAT-S03-previous-page](CAT-S03-previous-page.md) | catalog | positive | P2 | @regression @catalog @pagination | going to the previous page shows the first page again |
| [CAT-S04-sort-name-asc](CAT-S04-sort-name-asc.md) | catalog | positive | P2 | @regression @catalog @sorting | sorting by name A to Z orders the products alphabetically |
| [CAT-S05-sort-name-desc](CAT-S05-sort-name-desc.md) | catalog | positive | P3 | @regression @catalog @sorting | sorting by name Z to A orders the products in reverse alphabetical order |
| [CAT-S06-sort-price-asc](CAT-S06-sort-price-asc.md) | catalog | positive | P1 | @regression @catalog @sorting | sorting by price low to high orders the prices ascending |
| [CAT-S07-sort-price-desc](CAT-S07-sort-price-desc.md) | catalog | positive | P2 | @regression @catalog @sorting | sorting by price high to low orders the prices descending |
| [CAT-S08-sort-kept-on-next-page](CAT-S08-sort-kept-on-next-page.md) | catalog | positive | P2 | @regression @catalog @sorting @pagination | the sort order is kept on the next page |
| [CAT-S09-search-caption-and-count](CAT-S09-search-caption-and-count.md) | catalog | positive | P1 | @regression @catalog @search | a search shows the searched term and how many products were found |
| [CAT-S10-search-case-insensitive](CAT-S10-search-case-insensitive.md) | catalog | positive | P2 | @regression @catalog @search | searching is not case sensitive |
| [CAT-S11-search-no-match](CAT-S11-search-no-match.md) | catalog | negative | P2 | @regression @catalog @search @negative | a search without a match says that no products were found |
| [CAT-S12-search-too-short](CAT-S12-search-too-short.md) | catalog | negative | P3 | @regression @catalog @search @negative @boundary | a search term shorter than the minimum is not searched |
| [CAT-S13-clear-search](CAT-S13-clear-search.md) | catalog | positive | P2 | @regression @catalog @search | clearing the search shows the full product list again |
| [CAT-S14-filter-subcategory](CAT-S14-filter-subcategory.md) | catalog | positive | P1 | @regression @catalog @filter | filtering by a subcategory shows exactly its products |
| [CAT-S15-main-category](CAT-S15-main-category.md) | catalog | positive | P2 | @regression @catalog @filter | selecting a main category selects all of its subcategories |
| [CAT-S16-filter-brand](CAT-S16-filter-brand.md) | catalog | positive | P2 | @regression @catalog @filter | filtering by a brand shows only the products of that brand |
| [CAT-S17-untick-filter](CAT-S17-untick-filter.md) | catalog | positive | P2 | @regression @catalog @filter | unticking a filter shows the full product list again |
| [CAT-S18-eco-filter](CAT-S18-eco-filter.md) | catalog | positive | P2 | @regression @catalog @filter @sustainability | the eco-friendly filter shows only products with the eco badge |
| [CAT-S19-co2-rating](CAT-S19-co2-rating.md) | catalog | positive | P3 | @regression @catalog @sustainability | every product card shows its CO2 rating |
| [CAT-S20-out-of-stock](CAT-S20-out-of-stock.md) | catalog | positive | P2 | @regression @catalog | out of stock products are marked in the list |
| [CAT-S21-default-price-range](CAT-S21-default-price-range.md) | catalog | positive | P2 | @regression @catalog @filter @boundary | by default only products up to the default maximum price are listed |
| [CAT-S22-raise-max-price](CAT-S22-raise-max-price.md) | catalog | positive | P2 | @regression @catalog @filter @boundary | raising the maximum price lists the more expensive products too |
| [CAT-S23-sort-co2](CAT-S23-sort-co2.md) | catalog | positive | P3 | @regression @catalog @sorting | sorting by CO2 rating orders the ratings both ways, and the sort list has its six options |
| [CAT-S24-card-co2-rating](CAT-S24-card-co2-rating.md) | catalog | positive | P2 | @regression @catalog | every product card highlights the CO2 rating the shop holds for it |
| [CAT-S25-page-numbers](CAT-S25-page-numbers.md) | catalog | positive | P3 | @regression @catalog @boundary | a page number opens that page and the arrows stop at the first and the last page |
| [CAT-S26-category-and-brand](CAT-S26-category-and-brand.md) | catalog | positive | P2 | @regression @catalog @filters | a category and a brand together show only products of both |
| [CAT-S27-raise-min-price](CAT-S27-raise-min-price.md) | catalog | positive | P2 | @regression @catalog @filters | raising the minimum price hides the cheaper products and shows the new minimum |
| [CAT-S28-price-handle-names](CAT-S28-price-handle-names.md) | catalog | negative | P3 | @regression @catalog @accessibility @known-bug | the price range handles are named for screen readers |
| [CHK-S01-sign-in-or-guest](CHK-S01-sign-in-or-guest.md) | checkout | negative | P1 | @regression @checkout @negative @security | a visitor must sign in or continue as guest before the address step |
| [CHK-S02-guest-required-fields](CHK-S02-guest-required-fields.md) | checkout | negative | P2 | @regression @checkout @negative @validation | the guest form shows a required error for every field |
| [CHK-S03-guest-order](CHK-S03-guest-order.md) | checkout | positive | P1 | @regression @checkout @smoke | a guest can place a cash-on-delivery order |
| [CHK-S04-signed-in-greeting](CHK-S04-signed-in-greeting.md) | checkout | positive | P2 | @regression @checkout | a signed-in customer is greeted by name and goes straight to the address |
| [CHK-S05-address-required](CHK-S05-address-required.md) | checkout | negative | P2 | @regression @checkout @negative @validation | the address step cannot continue while a required field is empty |
| [CHK-S06-payment-method-required](CHK-S06-payment-method-required.md) | checkout | negative | P2 | @regression @checkout @negative @validation | the order cannot be placed before a payment method is chosen |
| [CHK-S07-bank-transfer](CHK-S07-bank-transfer.md) | checkout | positive | P1 | @regression @checkout @payment | bank transfer with valid details places the order |
| [CHK-S08-bank-transfer-invalid](CHK-S08-bank-transfer-invalid.md) | checkout | negative | P2 | @regression @checkout @negative @validation @payment | bank transfer details in the wrong format are refused field by field |
| [CHK-S09-credit-card](CHK-S09-credit-card.md) | checkout | positive | P1 | @regression @checkout @payment | credit card with valid details places the order |
| [CHK-S10-credit-card-invalid](CHK-S10-credit-card-invalid.md) | checkout | negative | P2 | @regression @checkout @negative @validation @payment | credit card details in the wrong format are refused field by field |
| [CHK-S11-card-expired](CHK-S11-card-expired.md) | checkout | negative | P1 | @regression @checkout @negative @boundary @payment | a credit card that expired last month is refused |
| [CHK-S12-card-expires-this-month](CHK-S12-card-expires-this-month.md) | checkout | positive | P1 | @regression @checkout @boundary @payment | a credit card that expires this month is accepted |
| [CHK-S13-empty-card-fields](CHK-S13-empty-card-fields.md) | checkout | negative | P2 | @regression @checkout @negative @validation @payment | empty credit card fields are named in the error message |
| [CHK-S14-gift-card](CHK-S14-gift-card.md) | checkout | positive | P2 | @regression @checkout @payment | gift card with valid details places the order |
| [CHK-S15-gift-card-invalid](CHK-S15-gift-card-invalid.md) | checkout | negative | P2 | @regression @checkout @negative @validation @payment | gift card details in the wrong format are refused field by field |
| [CHK-S16-bnpl-instalments-required](CHK-S16-bnpl-instalments-required.md) | checkout | negative | P2 | @regression @checkout @negative @validation @payment | buy now pay later cannot be confirmed without choosing the instalments |
| [CHK-S17-bnpl](CHK-S17-bnpl.md) | checkout | positive | P2 | @regression @checkout @payment | buy now pay later with instalments places the order |
| [CHK-S18-cart-empty-after-order](CHK-S18-cart-empty-after-order.md) | checkout | positive | P1 | @regression @checkout | after an order the cart is empty |
| [CHK-S19-sign-in-at-checkout](CHK-S19-sign-in-at-checkout.md) | checkout | positive | P1 | @regression @checkout | a customer who signs in at the checkout is greeted and finds the account address filled in |
| [CHK-S20-wrong-password-at-checkout](CHK-S20-wrong-password-at-checkout.md) | checkout | negative | P2 | @regression @checkout @negative | a wrong password at the checkout shows the invalid-credentials error |
| [CHK-S21-guest-email-format](CHK-S21-guest-email-format.md) | checkout | negative | P3 | @regression @checkout @negative | a guest email in the wrong format is refused |
| [CHK-S22-address-each-field-required](CHK-S22-address-each-field-required.md) | checkout | negative | P2 | @regression @checkout @negative | the address step stays closed while any one address field is empty |
| [CHK-S23-postcode-lookup-at-checkout](CHK-S23-postcode-lookup-at-checkout.md) | checkout | positive | P2 | @regression @checkout @integration | the postcode lookup at the checkout fills what the lookup API returns and explains a refused postcode |
| [CHK-S24-payment-lists](CHK-S24-payment-lists.md) | checkout | positive | P3 | @regression @checkout | the payment list offers the five methods and buy now pay later offers 3, 6, 9 and 12 instalments |
| [CHK-S25-card-holder-required](CHK-S25-card-holder-required.md) | checkout | negative | P2 | @regression @checkout @negative @known-bug | a card payment cannot go on without the card holder name |
| [CMP-S01-compare-two-products](CMP-S01-compare-two-products.md) | comparison | positive | P2 | @regression @smoke @comparison | two products are compared side by side with price and availability |
| [CMP-S02-show-differences](CMP-S02-show-differences.md) | comparison | positive | P3 | @regression @comparison | show differences only hides the specifications the products share |
| [CMP-S03-remove-product](CMP-S03-remove-product.md) | comparison | positive | P3 | @regression @comparison | removing a product from the comparison leaves the others |
| [CMP-S04-clear-all](CMP-S04-clear-all.md) | comparison | positive | P3 | @regression @comparison | clear all empties the comparison |
| [CMP-S05-maximum-four](CMP-S05-maximum-four.md) | comparison | negative | P3 | @regression @comparison @negative @boundary | no more than the maximum number of products can be compared |
| [CMP-S06-empty-comparison](CMP-S06-empty-comparison.md) | comparison | negative | P3 | @regression @comparison @negative | the comparison with nothing selected explains how to add products |
| [CONTACT-S01-send-message](CONTACT-S01-send-message.md) | contact | positive | P1 | @regression @smoke @contact | a complete message is sent and confirmed |
| [CONTACT-S02-empty-txt-attachment](CONTACT-S02-empty-txt-attachment.md) | contact | positive | P2 | @regression @contact @attachment | an empty .txt attachment is accepted |
| [CONTACT-S03-required-fields](CONTACT-S03-required-fields.md) | contact | negative | P1 | @regression @contact @negative @validation | the empty form shows a required error for every required field |
| [CONTACT-S04-invalid-email](CONTACT-S04-invalid-email.md) | contact | negative | P2 | @regression @contact @negative @validation | an invalid email address is rejected |
| [CONTACT-S05-message-too-short](CONTACT-S05-message-too-short.md) | contact | negative | P2 | @regression @contact @negative @boundary | a message one character shorter than the minimum is rejected |
| [CONTACT-S06-message-min-length](CONTACT-S06-message-min-length.md) | contact | positive | P2 | @regression @contact @boundary | a message of exactly the minimum length is accepted |
| [CONTACT-S07-attachment-wrong-type](CONTACT-S07-attachment-wrong-type.md) | contact | negative | P2 | @regression @contact @negative @attachment | an attachment that is not a .txt file is rejected |
| [CONTACT-S08-attachment-not-empty](CONTACT-S08-attachment-not-empty.md) | contact | negative | P2 | @regression @contact @negative @attachment | a .txt attachment with content is rejected |
| [CONTACT-S09-subject-options](CONTACT-S09-subject-options.md) | contact | positive | P3 | @regression @contact | the subject list offers the six support topics |
| [E2E-S01-full-customer-journey](E2E-S01-full-customer-journey.md) | e2e-journeys | positive | P1 | @regression @e2e | a new customer finds products, edits the cart, pays by card and finds the invoice |
| [E2E-S02-guest-becomes-customer](E2E-S02-guest-becomes-customer.md) | e2e-journeys | positive | P1 | @regression @e2e | a visitor fills the cart, creates an account at checkout, orders and finds the order after signing in again |
| [E2E-S03-rental-combo-discount](E2E-S03-rental-combo-discount.md) | e2e-journeys | positive | P1 | @regression @e2e @discount | renting a machine with a bought tool gives the combination discount up to the invoice |
| [INV-S01-list-row](INV-S01-list-row.md) | invoices | positive | P1 | @regression @invoices | the invoice list shows each order with its number, address, date and total |
| [INV-S02-list-empty](INV-S02-list-empty.md) | invoices | negative | P3 | @regression @invoices @negative | a customer without orders sees an empty invoice list |
| [INV-S03-section-headings](INV-S03-section-headings.md) | invoices | positive | P3 | @regression @invoices | the invoice details are grouped under their four section headings |
| [INV-S04-general-information](INV-S04-general-information.md) | invoices | positive | P1 | @regression @invoices | general information shows the number, date and total, and no subtotal or discount rows without a discount |
| [INV-S05-billing-address](INV-S05-billing-address.md) | invoices | positive | P1 | @regression @invoices | the billing address is the address of the order |
| [INV-S06-payment-cash-on-delivery](INV-S06-payment-cash-on-delivery.md) | invoices | positive | P2 | @regression @invoices | cash on delivery shows the payment method and no payment details |
| [INV-S07-payment-bank-transfer](INV-S07-payment-bank-transfer.md) | invoices | positive | P2 | @regression @invoices | a bank transfer shows the bank details as they were entered |
| [INV-S08-payment-card-masked](INV-S08-payment-card-masked.md) | invoices | negative | P1 | @regression @invoices @security @known-bug | a card payment shows the card holder but never the full card number or the CVV |
| [INV-S09-product-lines](INV-S09-product-lines.md) | invoices | positive | P1 | @regression @invoices | each product line shows quantity, unit price and line total under the column headings |
| [INV-S10-rental-combination-discount](INV-S10-rental-combination-discount.md) | invoices | positive | P1 | @regression @invoices @discount | a rental with a bought product shows the labelled combination discount and the rental note |
| [INV-S11-eco-discount](INV-S11-eco-discount.md) | invoices | positive | P2 | @regression @invoices @discount @visual | mostly eco-friendly products give the labelled eco discount, shown in green |
| [INV-S12-other-customers-invoice](INV-S12-other-customers-invoice.md) | invoices | negative | P1 | @regression @invoices @security | another customer cannot see an invoice through its address |
| [INV-S13-login-required](INV-S13-login-required.md) | invoices | negative | P2 | @regression @invoices @security | the invoices ask for a login first |
| [INV-S14-pdf-download](INV-S14-pdf-download.md) | invoices | positive | P2 | @regression @invoices @slow @known-bug | the invoice can be downloaded as a PDF once the shop has made it |
| [LOGIN-S01-valid-login](LOGIN-S01-valid-login.md) | login | positive | P1 | @regression @login @smoke | valid customer logs in and sees their name on the account page |
| [LOGIN-S02-unregistered-email](LOGIN-S02-unregistered-email.md) | login | negative | P1 | @regression @login @negative | an unregistered email gets the invalid-credentials error |
| [LOGIN-S03-wrong-password](LOGIN-S03-wrong-password.md) | login | negative | P1 | @regression @login @negative @security | a wrong password for an existing account gets the same invalid-credentials error |
| [LOGIN-S04-password-case-sensitive](LOGIN-S04-password-case-sensitive.md) | login | negative | P2 | @regression @login @negative @security | the password is case sensitive |
| [LOGIN-S05-sql-injection](LOGIN-S05-sql-injection.md) | login | negative | P2 | @regression @login @negative @security | an SQL injection in the password is refused like a wrong password |
| [LOGIN-S06-required-fields](LOGIN-S06-required-fields.md) | login | negative | P1 | @regression @login @negative @validation | email and password required errors when the fields are empty |
| [LOGIN-S07-email-required](LOGIN-S07-email-required.md) | login | negative | P2 | @regression @login @negative @validation | an empty email alone shows only the email required error |
| [LOGIN-S08-password-required](LOGIN-S08-password-required.md) | login | negative | P2 | @regression @login @negative @validation | an empty password alone shows only the password required error |
| [LOGIN-S09-email-format](LOGIN-S09-email-format.md) | login | negative | P2 | @regression @login @negative @validation | badly formatted email addresses are rejected with a format error |
| [LOGIN-S10-password-length-limits](LOGIN-S10-password-length-limits.md) | login | negative | P2 | @regression @login @negative @boundary @validation | a password shorter or longer than allowed gets a length error |
| [LOGIN-S11-password-length-boundaries](LOGIN-S11-password-length-boundaries.md) | login | positive | P3 | @regression @login @boundary | passwords of exactly the minimum and maximum length reach the server |
| [LOGIN-S12-email-spaces-ignored](LOGIN-S12-email-spaces-ignored.md) | login | positive | P3 | @regression @login @usability | spaces around the email address are ignored |
| [LOGIN-S13-lockout](LOGIN-S13-lockout.md) | login | negative | P1 | @regression @login @negative @security @boundary | three wrong passwords lock the account even for the right password |
| [LOGIN-S14-below-lockout](LOGIN-S14-below-lockout.md) | login | positive | P2 | @regression @login @boundary @security | two wrong passwords do not lock the account |
| [LOGIN-S15-show-hide-password](LOGIN-S15-show-hide-password.md) | login | positive | P3 | @regression @login @usability | the eye button shows and hides the password |
| [LOGIN-S16-form-links](LOGIN-S16-form-links.md) | login | positive | P3 | @regression @login @navigation | the login form links to registration and password recovery |
| [LOGIN-S17-account-requires-login](LOGIN-S17-account-requires-login.md) | login | negative | P1 | @regression @login @negative @security | account pages send a visitor who is not logged in to the login page |
| [LOGIN-S18-broken-session-token](LOGIN-S18-broken-session-token.md) | login | negative | P2 | @regression @login @negative @security | a broken session token does not open the account page |
| [LOGIN-S19-session-survives-reload](LOGIN-S19-session-survives-reload.md) | login | positive | P2 | @regression @login @session | the session survives a page reload |
| [LOGIN-S20-sign-out](LOGIN-S20-sign-out.md) | login | positive | P1 | @regression @login @session @security | signing out ends the session and the account pages ask for login again |
| [LOGIN-S21-page-texts](LOGIN-S21-page-texts.md) | login | positive | P3 | @regression @login @ui-text | the login page shows its heading, field labels, button text and Google sign-in |
| [LOGIN-S22-email-case-insensitive](LOGIN-S22-email-case-insensitive.md) | login | positive | P2 | @regression @login @usability | the email address is not case sensitive |
| [LOGIN-S23-error-announced](LOGIN-S23-error-announced.md) | login | negative | P3 | @regression @login @accessibility @negative | the login error is announced to screen readers |
| [NAV-S01-header-links](NAV-S01-header-links.md) | navigation | positive | P1 | @regression @smoke @navigation | the header links open the home, contact and sign-in pages |
| [NAV-S02-categories-menu](NAV-S02-categories-menu.md) | navigation | positive | P2 | @regression @navigation @catalog | the categories menu lists every category and opens the category page |
| [NAV-S03-language](NAV-S03-language.md) | navigation | positive | P2 | @regression @navigation @i18n | the chosen language translates the header and survives a reload |
| [NAV-S04-mobile-menu](NAV-S04-mobile-menu.md) | navigation | positive | P3 | @regression @navigation @responsive | on a small screen the menu opens from the menu button |
| [NAV-S05-chat-assistant](NAV-S05-chat-assistant.md) | navigation | positive | P3 | @regression @navigation @chat | the chat assistant opens with its quick actions and closes |
| [PDP-S01-product-information](PDP-S01-product-information.md) | product-detail | positive | P1 | @regression @smoke @product | the product page shows name, price, description, category, brand, image and CO2 rating |
| [PDP-S02-specifications](PDP-S02-specifications.md) | product-detail | positive | P3 | @regression @product | the specifications table lists every specification with its value |
| [PDP-S03-quantity-stepper](PDP-S03-quantity-stepper.md) | product-detail | positive | P2 | @regression @product @boundary | the quantity buttons change the quantity by one and never go below the minimum |
| [PDP-S04-quantity-limits](PDP-S04-quantity-limits.md) | product-detail | negative | P2 | @regression @product @negative @boundary | a typed quantity outside the allowed range is corrected to the nearest limit |
| [PDP-S05-out-of-stock](PDP-S05-out-of-stock.md) | product-detail | negative | P1 | @regression @product @negative @cart | an out of stock product cannot be added to the cart |
| [PDP-S06-favourites-requires-login](PDP-S06-favourites-requires-login.md) | product-detail | negative | P2 | @regression @product @negative @favourites | a visitor who is not logged in cannot add a product to favourites |
| [PDP-S07-related-products](PDP-S07-related-products.md) | product-detail | positive | P2 | @regression @product | related products are other products of the same category |
| [PDP-S08-unknown-product](PDP-S08-unknown-product.md) | product-detail | negative | P3 | @regression @product @negative | an unknown product address shows no product and nothing to buy |
| [REG-S01-register-and-login](REG-S01-register-and-login.md) | registration | positive | P1 | @regression @registration @smoke @boundary | a new customer registers and logs in with the new account |
| [REG-S02-required-fields](REG-S02-required-fields.md) | registration | negative | P1 | @regression @registration @negative @validation | the empty registration form shows a required error for every field |
| [REG-S03-date-of-birth-format](REG-S03-date-of-birth-format.md) | registration | negative | P2 | @regression @registration @negative @validation | a date of birth in the wrong format is rejected |
| [REG-S04-under-minimum-age](REG-S04-under-minimum-age.md) | registration | negative | P1 | @regression @registration @negative @boundary | a customer one day younger than 18 cannot register |
| [REG-S05-over-maximum-age](REG-S05-over-maximum-age.md) | registration | negative | P3 | @regression @registration @negative @boundary | a customer aged 75 or older cannot register |
| [REG-S06-invalid-email](REG-S06-invalid-email.md) | registration | negative | P2 | @regression @registration @negative @validation | an invalid email address is rejected at registration |
| [REG-S07-email-taken](REG-S07-email-taken.md) | registration | negative | P1 | @regression @registration @negative | an email address that is already registered is rejected |
| [REG-S08-phone-digits-only](REG-S08-phone-digits-only.md) | registration | negative | P2 | @regression @registration @negative @validation | a phone number with letters is rejected |
| [REG-S09-password-too-short](REG-S09-password-too-short.md) | registration | negative | P1 | @regression @registration @negative @boundary @security @known-bug | a password one character shorter than the minimum is rejected |
| [REG-S10-password-composition](REG-S10-password-composition.md) | registration | negative | P2 | @regression @registration @negative @security | a password missing an uppercase letter, a digit or a symbol is rejected |
| [REG-S11-leaked-password](REG-S11-leaked-password.md) | registration | negative | P2 | @regression @registration @negative @security | a password that appeared in a data leak is rejected |
| [REG-S12-name-too-long](REG-S12-name-too-long.md) | registration | negative | P3 | @regression @registration @negative @boundary | first and last names longer than allowed are rejected |
| [REG-S13-postcode-lookup](REG-S13-postcode-lookup.md) | registration | positive | P2 | @regression @registration | the postcode lookup fills street, city and state |
| [REG-S14-password-rules-hint](REG-S14-password-rules-hint.md) | registration | positive | P3 | @regression @registration @usability | the password field explains the four password rules |
| [REG-S15-eighteenth-birthday](REG-S15-eighteenth-birthday.md) | registration | positive | P2 | @regression @registration @boundary | a customer who turns 18 today can register |
| [REG-S16-page-texts](REG-S16-page-texts.md) | registration | positive | P3 | @regression @registration @ui-text | the registration page shows its heading, a label for every field and the address hint |
| [REG-S17-email-taken-other-case](REG-S17-email-taken-other-case.md) | registration | negative | P1 | @regression @registration @negative @security | an already registered email typed in capitals is rejected |
| [REG-S18-show-hide-password](REG-S18-show-hide-password.md) | registration | positive | P3 | @regression @registration @usability | the eye button shows and hides the registration password |
| [REG-S19-password-strength-meter](REG-S19-password-strength-meter.md) | registration | positive | P3 | @regression @registration @usability @known-bug | the password strength meter rises from weak to a strong level |
| [REG-S20-postcode-lookup-values](REG-S20-postcode-lookup-values.md) | registration | positive | P2 | @regression @registration @integration | the postcode lookup fills the street, city and state that the lookup API returns |
| [TOOL-S04-search](TOOL-S04-search.md) | purchase | positive | P2 | @regression @catalog | search lists only matching products with their prices |
| [TOOL-S05-add-to-cart-notification](TOOL-S05-add-to-cart-notification.md) | purchase | positive | P1 | @regression @smoke @cart | adding to the cart shows a notification and updates the counter |
| [TOOL-S06-cart-line-total](TOOL-S06-cart-line-total.md) | purchase | positive | P2 | @regression @cart @pricing | cart line total is unit price times quantity |
| [TOOL-S07-thor-hammer-limit](TOOL-S07-thor-hammer-limit.md) | purchase | negative | P2 | @regression @cart @negative @business-rule | Thor Hammer cannot be added to the cart more than once |
| [TOOL-S08-checkout-invoice](TOOL-S08-checkout-invoice.md) | purchase | positive | P1 | @regression @smoke @checkout | cash-on-delivery order shows an invoice number |
