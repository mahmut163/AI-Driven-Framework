# CHK-S25-card-holder-required

**a card payment cannot go on without the card holder name**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@checkout` `@negative` `@known-bug`
- **Story:** checkout
- **Acceptance criterion:** A card payment cannot continue without the card holder name
- **Test data:** `card: buildCreditCard(), then the holder emptied`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com and its API are reachable (precheck passed)
- The cart is filled through the API (seedCart: 1 x Claw Hammer)
- A new e2e customer, registered and logged in through the API (fixture signedInCustomer)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Go to the payment step, choose Credit Card and fill a valid card | `fillCreditCard()` | The button is enabled |
| 2 | Empty the card holder name | `cardHolderInput.fill('')` | One field error; the button is disabled |

## Expected outcome

- No card payment without a holder

## Cleanup

- Creates a real e2e customer account through the API on the shared demo site; the site has no account deletion and resets its data periodically

## Open questions

- KNOWN BUG (first run 2026-11-20, page snapshot): with the holder emptied no error appears and 'Check payment' stays enabled; the form does not require the holder. Marked test.fail until fixed.
- Also to confirm: the site's source text for this error is 'Only letters and spaces are allowed.' (en.json, credit-card.name-required), which would not tell the customer that the name is missing.
