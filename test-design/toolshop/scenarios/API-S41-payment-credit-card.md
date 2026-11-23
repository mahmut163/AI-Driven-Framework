# API-S41-payment-credit-card

**a credit card valid until next month is accepted**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@api`
- **Story:** api-payment
- **Acceptance criterion:** Valid details of every payment method are accepted
- **Test data:** `details: buildCreditCard() (expiry next month)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Check the payment | `POST payment/check` | 200; 'Payment was successful' |

## Expected outcome

- The payment method can be used

## Cleanup

- None (read-only scenario).
