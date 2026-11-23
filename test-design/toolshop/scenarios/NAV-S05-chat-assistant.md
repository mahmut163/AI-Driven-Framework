# NAV-S05-chat-assistant

**the chat assistant opens with its quick actions and closes**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@navigation` `@chat`
- **Story:** navigation
- **Acceptance criterion:** The chat assistant opens with its quick actions and closes again
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Open the home page and press the chat button | `productListPage.chat.open()` | The chat window opens |
| 2 | Read the quick actions | `chat.quickActions` | Find a product, Order a product, Checkout, Create support ticket |
| 3 | Close the chat | `chat.close()` | The chat window is gone |

## Expected outcome

- The assistant is available from every page

## Cleanup

- None (read-only scenario).

## Open questions

- The assistant's conversations (find/order/checkout/support ticket) are a module of their own and are not covered here
