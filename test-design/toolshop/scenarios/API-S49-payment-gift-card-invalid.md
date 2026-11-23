# API-S49-payment-gift-card-invalid

**a gift card in the wrong format is refused (422)**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-payment
- **Acceptance criterion:** A gift card number in the wrong format is refused
- **Test data:** `details: giftCards.invalid`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Check a gift card with a malformed number and code | `POST payment/check` | 422; an error for gift_card_number |

## Expected outcome

- Malformed gift cards are refused

## Cleanup

- None (read-only scenario).
