# Coverage map: Login (/auth/login)

Every field and behaviour the visitor meets on the login page, and what checks it. Status: **covered** (a test
asserts it), **not checked** (with the reason), **gap** (should be tested, no test yet). Module tests:
LOGIN-Sxx (`ui-tests/toolshop/specs/login.spec.ts`), API-S01..S03 (`api-tests/toolshop/specs/auth.spec.ts`).
Source of the field list: the site's `auth/login/login.component.html`. Update this file in the same change as
the tests.

## Page and texts

| Field / element | What is right | Covered by | Status |
|---|---|---|---|
| Page heading | "Login" | LOGIN-S21 | covered |
| Field labels | "Email address", "Password" (each label belongs to its field: the field's accessible name) | LOGIN-S21 | covered |
| Login button text | "Login" | LOGIN-S21 | covered |
| "Sign in with Google" button | shown on the live site | LOGIN-S21 | covered |
| Separator between Google and the form | "or use" text | - | not checked: decoration only |
| "Register your account" link | opens /auth/register | LOGIN-S16 | covered |
| "Forgot your Password?" link | opens /auth/forgot-password | LOGIN-S16 | covered |

## Email field

| Rule | What is right | Covered by | Status |
|---|---|---|---|
| Required | "Email is required" under the field, nothing sent | LOGIN-S06, LOGIN-S07 | covered |
| Format | "Email format is invalid" for several bad formats | LOGIN-S09 | covered |
| Spaces around the address | ignored, login works | LOGIN-S12 | covered |
| Letter case of the email | `CUSTOMER@...` logs in like `customer@...` | LOGIN-S22 | covered |

## Password field

| Rule | What is right | Covered by | Status |
|---|---|---|---|
| Required | "Password is required" under the field | LOGIN-S06, LOGIN-S08 | covered |
| Length limits | "Password length is invalid" below the minimum and above the maximum | LOGIN-S10 | covered |
| Length boundaries | exactly min and max length reach the server | LOGIN-S11 | covered |
| Case sensitive | swapped case is a wrong password | LOGIN-S04 | covered |
| Eye button | shows and hides the password | LOGIN-S15 | covered |
| Masked by default | input type is `password` when the page opens | LOGIN-S15 | covered |

## Answers of the server

| Situation | What is right | Covered by | Status |
|---|---|---|---|
| Right email and password | account page, user's name in the menu | LOGIN-S01, API-S01 | covered |
| Unknown email | "Invalid email or password" | LOGIN-S02 | covered |
| Wrong password | the same message (does not reveal which accounts exist) | LOGIN-S03, API-S02 | covered |
| SQL injection | refused like a wrong password | LOGIN-S05 | covered |
| Empty request (API) | 401 | API-S03 | covered |
| 3 wrong passwords | account locked, the right password is refused too | LOGIN-S13 | covered |
| 2 wrong passwords | not locked | LOGIN-S14 | covered |
| Error announced to screen readers | the error box has `aria-live="assertive"` | LOGIN-S23 | covered |
| Two-factor code (TOTP) step | code field and "Verify" button after the password, wrong code refused | - | not checked: needs an account with 2FA set up; the shared site gives no safe way to create one without touching the demo accounts. Candidate for an API-prepared account later |
| Google sign-in | redirects to Google | - | not checked: would sign in to a real third-party account; out of scope |

## Session

| Behaviour | What is right | Covered by | Status |
|---|---|---|---|
| Account pages without login | redirect to /auth/login | LOGIN-S17 | covered |
| Broken token | account page does not open | LOGIN-S18 | covered |
| Page reload | still logged in | LOGIN-S19 | covered |
| Sign out | session ends, account pages ask for login | LOGIN-S20 | covered |
| Already logged in visitor opens /auth/login | sent to the account page (or shown the form) | - | not checked: the expected behaviour is not specified; open question for the product owner |

## Gaps closed

LOGIN-S21..S23 were added from this map (2026-11-20). No open gaps; the items marked **not checked** keep their reasons.
