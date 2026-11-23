# CONTACT-S07-attachment-wrong-type

**an attachment that is not a .txt file is rejected**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@contact` `@negative` `@attachment`
- **Story:** contact
- **Acceptance criterion:** An attachment that is not a .txt file is rejected
- **Test data:** `attachment: attachments.emptyPdf (e2e-empty.pdf, 0 bytes)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the contact page | `contactPage.open()` | The contact form is shown |
| 2 | Fill in a valid form, attach an empty .pdf and press Send | `contactPage.send(buildContactMessage({ attachment: attachments.emptyPdf }))` | 'File should have a txt extension.' under the attachment |
| 3 | Look for a confirmation | `contactPage.successMessage` | No confirmation; nothing is sent |

## Expected outcome

- Only .txt files are allowed

## Cleanup

- None (read-only scenario).
