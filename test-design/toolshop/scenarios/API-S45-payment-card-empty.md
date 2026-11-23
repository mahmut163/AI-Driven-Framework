# API-S45-payment-card-empty

**a credit card without details names every missing field (422)**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-payment
- **Acceptance criterion:** A credit card needs number, expiry, CVV and holder
- **Test data:** `details: {}`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Check a credit card without details | `POST payment/check` | 422; errors for credit_card_number, expiration_date, cvv and card_holder_name |

## Expected outcome

- Every missing field is named

## Cleanup

- None (read-only scenario).
