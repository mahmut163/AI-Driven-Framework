# API-S56-invoices-no-token

**invoices without a token are refused with 401**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@api` `@negative` `@security`
- **Story:** api-invoices
- **Acceptance criterion:** Invoices need a login
- **Test data:** —

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | List invoices without a token | `GET invoices` | 401; 'Unauthorized' |

## Expected outcome

- Invoices are private

## Cleanup

- None (read-only scenario).
