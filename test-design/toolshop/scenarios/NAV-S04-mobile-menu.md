# NAV-S04-mobile-menu

**on a small screen the menu opens from the menu button**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@navigation` `@responsive`
- **Story:** navigation
- **Acceptance criterion:** On a small screen the menu is collapsed behind the menu button
- **Test data:** `viewport: viewports.mobile (375 x 812)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page on a 375 px wide screen | `page.setViewportSize(viewports.mobile), productListPage.open()` | The menu links are hidden |
| 2 | Press the menu button | `header.menuToggle` | The menu opens and 'Contact' is visible |

## Expected outcome

- The header works on phones

## Cleanup

- None (read-only scenario).
