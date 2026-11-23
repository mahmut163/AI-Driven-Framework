# NAV-S03-language

**the chosen language translates the header and survives a reload**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@navigation` `@i18n`
- **Story:** navigation
- **Acceptance criterion:** Choosing a language translates the header and is remembered after a reload
- **Test data:** `language: de` `labels: menuLabels.de`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and choose DE in the language menu | `header.selectLanguage('de')` | Header shows Kontakt, Kategorien, Einloggen |
| 2 | Reload the page | `page.reload()` | The language menu still shows DE and Home reads 'Start' |

## Expected outcome

- The interface language is applied and remembered

## Cleanup

- The choice is stored in the browser (localStorage 'language'); a clean context starts in EN

## Open questions

- Seven languages are offered (DE, EL, EN, ES, FR, NL, TR); only DE is checked here. Full translation coverage is a separate check.
