# CONTACT-S06-message-min-length

**a message of exactly the minimum length is accepted**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@contact` `@boundary`
- **Story:** contact
- **Acceptance criterion:** A message of exactly 50 characters is accepted
- **Test data:** `message: textOfLength(50)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the contact page | `contactPage.open()` | The contact form is shown |
| 2 | Fill in a valid form with a message of exactly 50 characters and press Send | `contactPage.send(buildContactMessage({ message: textOfLength(50) }))` | No message error; the thank-you confirmation is shown |

## Expected outcome

- The lower boundary itself is accepted

## Cleanup

- Sends a real message to the shared demo site; sender is e2e-contact-<timestamp>@example.com and the text starts with 'e2e automated check' so it is recognisable as test traffic

## Open questions

- No maximum length is enforced on the message (260 characters were accepted during exploration). Is there an upper limit?
