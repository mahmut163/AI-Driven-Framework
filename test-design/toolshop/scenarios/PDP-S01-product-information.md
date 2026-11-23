# PDP-S01-product-information

**the product page shows name, price, description, category, brand, image and CO2 rating**

- **Type:** positive · **Priority:** P1 · **Tags:** `@regression` `@smoke` `@product`
- **Story:** product-detail
- **Acceptance criterion:** The product page shows the name, price, description, category, brand, image and CO2 rating
- **Test data:** `product: Combination Pliers; expected values: api.productDetails (what the shop holds now)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The expected values are read from the API at run time (api.productDetails): visitors of the shared site edit categories, brands and specifications

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Search for 'Combination Pliers' on the home page and open it | `productListPage.openProduct(products.combinationPliers.name)` | The product page opens |
| 2 | Check the header of the product | `productDetailPage.productName, unitPrice, description` | The name, the price and a non-empty description, as the shop holds them |
| 3 | Check the badges and the picture | `productDetailPage.categoryBadge, brandBadge, image` | The category and brand the shop holds for the product; image alt text 'Combination Pliers' |
| 4 | Check the CO2 scale | `productDetailPage.co2ActiveRating` | The scale shows A-E with the shop's rating for the product highlighted |

## Expected outcome

- Everything a customer needs to decide is on the page and correct

## Cleanup

- None (read-only scenario).
