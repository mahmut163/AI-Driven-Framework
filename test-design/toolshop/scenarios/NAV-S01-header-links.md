# NAV-S01-header-links

**the header links open the home, contact and sign-in pages**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@smoke` `@navigation`
- **Story:** navigation
- **Acceptance criterion:** The header links open the home, contact and sign-in pages
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The header is shown |
| 2 | Click 'Contact' | `header.contactLink` | /contact opens with the 'Contact' heading |
| 3 | Click 'Sign in' | `header.signInLink` | /auth/login opens |
| 4 | Click the Toolshop logo | `header.logo` | The home page opens |
| 5 | Go to Contact again and click 'Home' | `header.contactLink, header.homeLink` | The home page opens |

## Expected outcome

- Every header link reaches its page

## Cleanup

- None (read-only scenario).
