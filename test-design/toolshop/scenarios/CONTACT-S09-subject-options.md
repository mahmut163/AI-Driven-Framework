# CONTACT-S09-subject-options

**the subject list offers the six support topics**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@contact`
- **Story:** contact
- **Acceptance criterion:** The subject list offers exactly the six support topics
- **Test data:** `subjects: subjects (data/contact.ts)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the contact page | `contactPage.open()` | The contact form is shown |
| 2 | Open the subject list | `contactPage.subjectChoices` | Customer service, Webmaster, Return, Payments, Warranty, Status of my order (in this order), after the 'Select a subject *' placeholder |

## Expected outcome

- The subject list matches the support topics

## Cleanup

- None (read-only scenario).
