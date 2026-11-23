# INV-S13-login-required

**the invoices ask for a login first**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@invoices` `@security`
- **Story:** invoices
- **Acceptance criterion:** The invoice pages need a login
- **Test data:** —

## Preconditions

- practicesoftwaretesting.com is reachable (precheck passed)
- Clean browser, not logged in

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open /account/invoices | `invoicesPage.open()` | The login page opens instead |

## Expected outcome

- No invoice data without a login

## Cleanup

- None (read-only scenario).
