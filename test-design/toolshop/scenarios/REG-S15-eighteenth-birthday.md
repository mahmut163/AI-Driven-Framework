# REG-S15-eighteenth-birthday

**a customer who turns 18 today can register**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@registration` `@boundary`
- **Story:** registration
- **Acceptance criterion:** A customer who turns 18 today can register
- **Test data:** `dateOfBirth: isoDateYearsAgo(18) (18th birthday is today)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Fill in a valid registration for a customer whose 18th birthday is today and press Register | `registerPage.register(buildRegistration({ dateOfBirth: isoDateYearsAgo(18) }))` | The login page opens (the customer is 18) |

## Expected outcome

- The minimum age is inclusive: 18 years old on the day of the 18th birthday

## Cleanup

- Creates a real customer account on the shared demo site once the bug is fixed

## Open questions

- KNOWN BUG (measured 2026-11-18 against the API): on the 18th birthday the server answers 'Customer must be 18 years old.'; one day later it is accepted. The test keeps the required behaviour and is marked test.fail until fixed.
- ROOT CAUSE (source: API/app/Http/Requests/Customer/StoreCustomer.php): the rule builds both limits from ONE mutable Carbon date: $dt->subYears(18) then $dt->subYears(75), so the upper limit is 18 + 75 = 93 years; and 'before:<18 years ago>' is strict, so the 18th birthday itself is refused. Fix: use two dates (now()->subYears(18), now()->subYears(75)) and 'before_or_equal'.
