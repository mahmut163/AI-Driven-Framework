# API-S39-payment-cash-on-delivery

**cash on delivery is accepted**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@api` `@smoke`
- **Story:** api-payment
- **Acceptance criterion:** Valid details of every payment method are accepted
- **Test data:** `method: cash-on-delivery`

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
