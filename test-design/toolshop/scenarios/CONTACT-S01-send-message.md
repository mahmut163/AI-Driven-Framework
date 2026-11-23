# CONTACT-S01-send-message

**a complete message is sent and confirmed**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@smoke` `@contact`
- **Story:** contact
- **Acceptance criterion:** A visitor who fills in all required fields gets a thank-you confirmation
- **Test data:** `message: buildContactMessage() (subject Webmaster, message 70 characters)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the contact page | `contactPage.open()` | The contact form is shown |
| 2 | Fill in first name, last name, email, subject and a message of 70 characters | `contactPage.fill(buildContactMessage())` | No field shows an error |
| 3 | Press Send | `contactPage.submit()` | 'Thanks for your message! We will contact you shortly.' (messages.contact.sent) |
| 4 | Look at the form | `contactPage.submitButton` | The form is replaced by the confirmation (Send button gone) |

## Expected outcome

- A valid message is accepted and confirmed

## Cleanup

- Sends a real message to the shared demo site; sender is e2e-contact-<timestamp>@example.com and the text starts with 'e2e automated check' so it is recognisable as test traffic
