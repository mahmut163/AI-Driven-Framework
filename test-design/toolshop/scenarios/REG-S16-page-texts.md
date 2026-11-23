# REG-S16-page-texts

**the registration page shows its heading, a label for every field and the address hint**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@registration` `@ui-text`
- **Story:** registration
- **Acceptance criterion:** The registration page shows its heading, a label for every field and the address hint
- **Test data:** `texts: messages.registration (pageTitle, labels, addressHint)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form is shown |
| 2 | Read the heading | `registerPage.heading` | 'Customer registration' |
| 3 | Read the accessible name of each of the 12 fields | `fieldsByLabel() toHaveAccessibleName` | Each name starts with the field's label (First name ... Password) |
| 4 | Read the address hint | `registerPage.addressHint` | 'Choose your country and enter the postal code and house number. Street, city and state will be filled in automatically.' |

## Expected outcome

- The visitor (and a screen reader) can tell what each field is for

## Cleanup

- None (read-only scenario).
