# CONTACT-S02-empty-txt-attachment

**an empty .txt attachment is accepted**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@contact` `@attachment`
- **Story:** contact
- **Acceptance criterion:** An empty .txt attachment is accepted with the message
- **Test data:** `attachment: attachments.emptyText (e2e-empty.txt, 0 bytes)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the contact page | `contactPage.open()` | The contact form is shown |
| 2 | Fill in all required fields and attach an empty .txt file | `contactPage.fill({..., attachment: attachments.emptyText})` | No attachment error |
| 3 | Press Send | `contactPage.submit()` | The thank-you confirmation is shown |

## Expected outcome

- The only allowed attachment (empty .txt) goes through

## Cleanup

- Sends a real message to the shared demo site; sender is e2e-contact-<timestamp>@example.com and the text starts with 'e2e automated check' so it is recognisable as test traffic
