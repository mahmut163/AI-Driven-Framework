# API-S50-payment-unknown-method

**an unknown payment method is refused (422)**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative` `@known-bug`
- **Story:** api-payment
- **Acceptance criterion:** Only the shop's five payment methods are accepted
- **Test data:** `method: 'e2e-unknown-method'`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Check a payment with a method the shop does not have | `POST payment/check` | 422 |

## Expected outcome

- Unknown methods are refused

## Cleanup

- None (read-only scenario).

## Open questions

- Known bug (new, found by this test): the API answers 200 'Payment was successful' for any unknown method (PaymentController has no else branch). POST invoices does check the list. The test is marked test.fail until it is fixed.
