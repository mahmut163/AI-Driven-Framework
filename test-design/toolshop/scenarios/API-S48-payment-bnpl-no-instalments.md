# API-S48-payment-bnpl-no-instalments

**buy now pay later without a number of instalments is refused (422)**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-payment
- **Acceptance criterion:** Buy now pay later needs the number of instalments
- **Test data:** `details: {}`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Check buy now pay later without instalments | `POST payment/check` | 422; 'The payment details.monthly installments field is required.' |

## Expected outcome

- Instalments are required

## Cleanup

- None (read-only scenario).
