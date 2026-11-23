# CONTACT-S08-attachment-not-empty

**a .txt attachment with content is rejected**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@contact` `@negative` `@attachment`
- **Story:** contact
- **Acceptance criterion:** A .txt attachment with content is rejected because it must be empty
- **Test data:** `attachment: attachments.nonEmptyText (e2e-notes.txt, 22 bytes)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the contact page | `contactPage.open()` | The contact form is shown |
| 2 | Fill in a valid form, attach a .txt file with content and press Send | `contactPage.send(buildContactMessage({ attachment: attachments.nonEmptyText }))` | 'File should be empty.' under the attachment |
| 3 | Look for a confirmation | `contactPage.successMessage` | No confirmation; nothing is sent |

## Expected outcome

- Attachments must be empty (0 kb), as the hint under the field says

## Cleanup

- None (read-only scenario).
