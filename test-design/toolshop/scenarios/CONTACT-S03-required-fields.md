# CONTACT-S03-required-fields

**the empty form shows a required error for every required field**

- **Type:** negative · **Priority:** P1 · **Tags:** `@regression` `@contact` `@negative` `@validation`
- **Story:** contact
- **Acceptance criterion:** Submitting the empty form shows a required error for each required field
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the contact page | `contactPage.open()` | The contact form is shown |
| 2 | Press Send without filling anything | `contactPage.submit()` | 'First name is required', 'Last name is required', 'Email is required', 'Subject is required', 'Message is required' under their fields |
| 3 | Look for a confirmation | `contactPage.successMessage` | No confirmation; nothing is sent |

## Expected outcome

- Every required field is validated and named

## Cleanup

- None (read-only scenario).
