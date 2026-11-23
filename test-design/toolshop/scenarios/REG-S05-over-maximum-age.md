# REG-S05-over-maximum-age

**a customer aged 75 or older cannot register**

- **Type:** negative · **Priority:** P3 · **Tags:** `@regression` `@registration` `@negative` `@boundary`
- **Story:** registration
- **Acceptance criterion:** A customer aged 75 or older cannot register
- **Test data:** `dateOfBirth: isoDateYearsAgo(75, 1) (75 years and 1 day old)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the registration page | `registerPage.open()` | The registration form with 12 fields is shown |
| 2 | Fill in a valid registration with a date of birth 75 years and 1 day ago and press Register | `registerPage.register(buildRegistration({ dateOfBirth }))` | Server error 'Customer must be younger than 75 years old.' |
| 3 | Check where the user is | `page URL` | Still on /auth/register; no account is created |

## Expected outcome

- The maximum age is enforced

## Cleanup

- Rejected before an account exists; nothing to clean

## Open questions

- KNOWN BUG (measured 2026-11-18 against the API): ages 75 to 92 are accepted; only 93 and older are rejected, with the message 'Customer must be younger than 75 years old.'. The test keeps the required behaviour and is marked test.fail until fixed.
- ROOT CAUSE (source: API/app/Http/Requests/Customer/StoreCustomer.php): the rule builds both limits from ONE mutable Carbon date: $dt->subYears(18) then $dt->subYears(75), so the upper limit is 18 + 75 = 93 years; and 'before:<18 years ago>' is strict, so the 18th birthday itself is refused. Fix: use two dates (now()->subYears(18), now()->subYears(75)) and 'before_or_equal'.
- An upper age limit for customers is unusual; is it a real business rule or test data for the training site?
