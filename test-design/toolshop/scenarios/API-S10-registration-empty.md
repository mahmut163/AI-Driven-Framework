# API-S10-registration-empty

**an empty registration names every required field with 422**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@api` `@negative`
- **Story:** api-registration
- **Acceptance criterion:** An empty registration names every required field
- **Test data:** `body: {}`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Send an empty registration | `POST users/register` | 422; errors for first_name, last_name, email and password |

## Expected outcome

- The client learns every missing field at once

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data

## Open questions

- Validation errors come as { field: [...] } here (form request), but as { message, errors } on inline-validated endpoints such as payment/check.
