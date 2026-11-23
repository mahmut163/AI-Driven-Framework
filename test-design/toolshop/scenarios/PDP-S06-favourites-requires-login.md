# PDP-S06-favourites-requires-login

**a visitor who is not logged in cannot add a product to favourites**

- **Type:** negative · **Priority:** P2 · **Tags:** `@regression` `@product` `@negative` `@favourites`
- **Story:** product-detail
- **Acceptance criterion:** A visitor who is not logged in cannot add a product to favourites
- **Test data:** —

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Search for 'Combination Pliers' on the home page and open it | `productListPage.openProduct(products.combinationPliers.name)` | The product page opens |
| 2 | Press 'Add to favourites' | `productDetailPage.addToFavoritesButton` | Notification 'Unauthorized, can not add product to your favorite list.' |

## Expected outcome

- Favourites need an account

## Cleanup

- None (read-only scenario).

## Open questions

- The button is active for visitors and only fails after the click; should it ask the visitor to sign in instead?
