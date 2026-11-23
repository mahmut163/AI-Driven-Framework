# API-S19-registration-last-name-too-long

**a last name longer than the limit is refused with 422**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@api` `@negative` `@boundary`
- **Story:** api-registration
- **Acceptance criterion:** The last name has at most 20 characters
- **Test data:** `lastName: 21 characters (rules.lastNameMaxLength + 1)`

## Preconditions

- The Toolshop API (settings.json -> targets.toolshop.api_url) is reachable (precheck passed)
- The site's seed data is loaded (50 products)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Register with a 21-character last name | `POST users/register` | 422; an error for last_name |

## Expected outcome

- Field limits are enforced by the API

## Cleanup

- Nothing to delete: the e2e customer, cart or order stays on the shared demo site until it resets its data
