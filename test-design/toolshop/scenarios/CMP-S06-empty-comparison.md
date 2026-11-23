# CMP-S06-empty-comparison

**the comparison with nothing selected explains how to add products**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@comparison` `@negative`
- **Story:** comparison
- **Acceptance criterion:** Opening the comparison with nothing selected explains how to add products
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open /comparison directly without selecting anything | `comparisonPage.open()` | 'No products selected for comparison. Add products from the overview page.' and a 'Browse Products' link; no table |

## Expected outcome

- The empty state guides the user

## Cleanup

- None (read-only scenario).
