# Coverage map: Customer registration (/auth/register)

Every field and behaviour of the registration form, and what checks it. Status: **covered** (a test asserts it),
**known bug** (a test asserts the right behaviour and is marked `test.fail`), **not checked** (with the reason),
**gap** (should be tested, no test yet), **finding** (the site looks wrong; to confirm before a test asserts it).
Module tests: REG-Sxx (`ui-tests/toolshop/specs/registration.spec.ts`), API-S04..S10 (`api-tests/toolshop/specs/`).
Source of the field list: the live page (2026-11-20). Update this file in the same change as the tests.

## Page and texts

| Field / element | What is right | Covered by | Status |
|---|---|---|---|
| Page heading | "Customer registration" | REG-S16 | covered |
| Field labels | each field has its own label (First name, Last name, Date of Birth, Country, Postal code, House number, Street, City, State, Phone, Email address, Password) | REG-S16 | covered |
| Required marker | the `*` is in the placeholders; only "Date of Birth *" has it in the label | - | not checked: cosmetic inconsistency, noted for the product owner |
| Address hint | "Choose your country and enter the postal code and house number. Street, city and state will be filled in automatically." | REG-S16 | covered |
| Register button | submits the form | REG-S01 | covered |

## Personal data

| Field | Rule | Covered by | Status |
|---|---|---|---|
| First name | required | REG-S02 | covered |
| First name | at most 40 characters | REG-S12 | covered |
| Last name | required | REG-S02 | covered |
| Last name | at most 20 characters | REG-S12 | covered |
| Date of birth | required | REG-S02 | covered |
| Date of birth | `YYYY-MM-DD` format | REG-S03 | covered |
| Date of birth | one day younger than 18 is refused | REG-S04 | covered |
| Date of birth | turning 18 today is accepted | REG-S15 | known bug (`eighteenthBirthdayRejected`) |
| Date of birth | 75 or older is refused | REG-S05 | known bug (`maximumAgeNotEnforced`) |

## Address

| Field | Rule | Covered by | Status |
|---|---|---|---|
| Country | required | REG-S02 | covered |
| Country list | every country can be chosen | - | **finding**: Afghanistan (AF) is missing from the list (248 countries, ISO has 249). To confirm whether it is deliberate |
| Country list order | alphabetical | - | not checked: sorted by character code, so Åland Islands, Côte d'Ivoire and Réunion are out of place; cosmetic |
| Postal code, house number | required | REG-S02 | covered |
| Postcode lookup | fills street, city and state | REG-S13 | covered (only "not empty") |
| Postcode lookup values | street, city and state are the ones the shop's lookup API returns for that postcode | REG-S20 | covered |
| Street, city, state | required | REG-S02 | covered |

## Contact and access

| Field | Rule | Covered by | Status |
|---|---|---|---|
| Phone | required | REG-S02 | covered |
| Phone | digits only | REG-S08 | covered |
| Email | required | REG-S02 | covered |
| Email | format | REG-S06 | covered |
| Email | an already registered address is refused | REG-S07, API-S06 | covered |
| Email | the registered address typed in capitals is refused too (login ignores the case, LOGIN-S22, so two accounts would share one login) | REG-S17 | covered |
| Password | required | REG-S02 | covered |
| Password | at least 8 characters | REG-S09 | covered |
| Password | upper and lower case, a digit, a symbol | REG-S10 | covered |
| Password | not in a data leak | REG-S11 | covered |
| Password hint | the four rules are listed | REG-S14 | covered |
| Password too short message | names the real minimum (8) | REG-S09 | known bug (`passwordTooShortMessageWrong`): the site says "minimal 6 characters" |
| Password eye button | shows and hides the password | REG-S18 | covered |
| Password strength meter | the bar and the label grow with a stronger password | REG-S19 | known bug (`passwordStrengthMeterStuck`): stays at 0% even with real typing |

## Result

| Behaviour | What is right | Covered by | Status |
|---|---|---|---|
| Successful registration | login page opens; the new account can log in | REG-S01 | covered |
| Server error | shown in the form, the page stays on /auth/register | REG-S07 | covered |

## Closed from this map (2026-11-20)

- REG-S16..S20 added.
- REG-S09 now expects the message to name the real minimum (8) and is a known bug. Before this, the test asserted
  the wrong "6 characters" text, so it was green while it confirmed the bug.
- Still open: **F2**, Afghanistan is missing from the country list. It needs checking before a test asserts it.
