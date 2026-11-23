# REG-S13-postcode-lookup

**the postcode lookup fills street, city and state**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@registration`
- **Story:** registration
- **Acceptance criterion:** The postcode lookup fills street, city and state
- **Test data:** `address: Austria, postcode 1010, house number 1`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Choose Austria, type postcode 1010 and house number 1 | `registerPage.lookUpAddress(buildRegistration())` | Street, City and State are filled in automatically (not empty) |

## Expected outcome

- The address lookup saves typing

## Cleanup

- None (read-only scenario).

## Open questions

- The lookup returns made-up data (1010 Vienna came back as 'Mittersill, Vorarlberg' on 2026-11-18). The test only checks that fields are filled; the values are not trustworthy.
