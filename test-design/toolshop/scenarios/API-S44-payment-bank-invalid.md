# API-S44-payment-bank-invalid

**bank details in the wrong format are refused field by field (422)**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-payment
- **Acceptance criterion:** Bank details in the wrong format are refused field by field
- **Test data:** `details: bankTransfers.invalid`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Check a bank transfer with every field in the wrong format | `POST payment/check` | 422; errors for bank_name, account_name and account_number |

## Expected outcome

- Every wrong field is named

## Cleanup

- None (read-only scenario).
