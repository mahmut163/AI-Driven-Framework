# CONTACT-S04-invalid-email

**an invalid email address is rejected**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@contact` `@negative` `@validation`
- **Story:** contact
- **Acceptance criterion:** An invalid email address is rejected with a format error
- **Test data:** `email: invalidEmails.noAtSign ('e2e-not-an-email')`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the contact page | `contactPage.open()` | The contact form is shown |
| 2 | Fill in a valid message but an email without '@' and press Send | `contactPage.send(buildContactMessage({ email }))` | 'Email format is invalid' under the email field |
| 3 | Look for a confirmation | `contactPage.successMessage` | No confirmation; nothing is sent |

## Expected outcome

- Malformed email addresses are refused

## Cleanup

- None (read-only scenario).

## Open questions

- 'a@b' (no top-level domain) is accepted by the form (seen during exploration on 2026-11-18). Should the address require a domain like 'example.com'?
