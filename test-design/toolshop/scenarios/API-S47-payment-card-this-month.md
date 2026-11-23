# API-S47-payment-card-this-month

**a credit card that expires at the end of this month is accepted**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@api` `@boundary` `@known-bug`
- **Story:** api-payment
- **Acceptance criterion:** A card is valid until the end of its expiry month
- **Test data:** `expiry: cardExpiry(0)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Check a card that expires this month | `POST payment/check` | 200 |

## Expected outcome

- Cards are valid through their expiry month

## Cleanup

- None (read-only scenario).

## Open questions

- Known bug (CHK-S12): the API refuses it ('after:today' compares with the 1st of the month). The test is marked test.fail until it is fixed.
