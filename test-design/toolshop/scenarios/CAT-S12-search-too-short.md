# CAT-S12-search-too-short

**a search term shorter than the minimum is not searched**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@catalog` `@search` `@negative` `@boundary`
- **Story:** catalog
- **Acceptance criterion:** A search term shorter than three characters is not searched
- **Test data:** `term: searchTerms.tooShort ('pl')` `rule: rules.searchMinLength (3)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The catalog is read from the API at run time: the public site is shared (others add products and change categories) and resets hourly, so lists and counts are not fixed

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page | `productListPage.open()` | The product list is shown |
| 2 | Type 'pl' and press Search | `search('pl')` | Nothing happens: no caption, the list is unchanged |

## Expected outcome

- Terms under 3 characters are not sent

## Cleanup

- None (read-only scenario).

## Open questions

- Nothing tells the user why: no message about the 3-character minimum (the field is only marked invalid internally).
