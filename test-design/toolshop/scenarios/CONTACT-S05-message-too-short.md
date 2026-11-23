# CONTACT-S05-message-too-short

**a message one character shorter than the minimum is rejected**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@contact` `@negative` `@boundary`
- **Story:** contact
- **Acceptance criterion:** A message shorter than 50 characters is rejected
- **Test data:** `message: textOfLength(49)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the contact page | `contactPage.open()` | The contact form is shown |
| 2 | Fill in a valid form with a 49-character message and press Send | `contactPage.send(buildContactMessage({ message: textOfLength(49) }))` | 'Message must be minimal 50 characters' under the message |
| 3 | Look for a confirmation | `contactPage.successMessage` | No confirmation; nothing is sent |

## Expected outcome

- The lower boundary minus one is refused

## Cleanup

- None (read-only scenario).
