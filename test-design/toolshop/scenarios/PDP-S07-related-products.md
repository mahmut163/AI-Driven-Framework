# PDP-S07-related-products

**related products are other products of the same category**

- **Type:** positive · **Priority:** P2 · **Tags:** `@regression` `@product`
- **Story:** product-detail
- **Acceptance criterion:** Related products are other products of the same category and open their own page
- **Test data:** `product: Combination Pliers; its category from api.productDetails`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The expected values are read from the API at run time (api.productDetails): visitors of the shared site edit categories, brands and specifications

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Search for 'Combination Pliers' on the home page and open it | `productListPage.openProduct(products.combinationPliers.name)` | The product page opens |
| 2 | Look at 'Related products' | `productDetailPage.relatedProductNames` | At least one product; 'Combination Pliers' itself is not listed |
| 3 | Open the first related product | `productDetailPage.openRelated(name)` | Its own page opens with that name and the same category as Combination Pliers |

## Expected outcome

- Related products help the customer stay in the same category

## Cleanup

- None (read-only scenario).

## Open questions

- Each card nests a 'More information' link (href='#') inside the card link; screen readers announce two links per card
