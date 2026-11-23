# API-S46-payment-card-expired

**a credit card that expired last month is refused (422)**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@api` `@negative` `@boundary`
- **Story:** api-payment
- **Acceptance criterion:** An expired card is refused
- **Test data:** `expiry: cardExpiry(-1)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Check a card that expired last month | `POST payment/check` | 422; 'The payment details.expiration date field must be a date after today.' |

## Expected outcome

- Expired cards cannot pay

## Cleanup

- None (read-only scenario).
