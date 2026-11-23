# PDP-S02-specifications

**the specifications table lists every specification with its value**

- **Type:** positive · **Priority:** P3 · **Tags:** `@regression` `@product`
- **Story:** product-detail
- **Acceptance criterion:** The specifications table lists every specification with its value and unit
- **Test data:** `specifications: api.productDetails(...).specifications (at least one row)`

## Preconditions

- Browser has no saved session (clean context)
- practicesoftwaretesting.com is reachable (precheck passed)
- The expected values are read from the API at run time (api.productDetails): visitors of the shared site edit categories, brands and specifications

## Steps

| # | Action | Automation | Expected result |
| --- | --- | --- | --- |
| 1 | Search for 'Combination Pliers' on the home page and open it | `productListPage.openProduct(products.combinationPliers.name)` | The product page opens |
| 2 | Read the Specifications table | `productDetailPage.specificationRows, specificationValue(name)` | One row per specification the shop holds, each with its value and unit (e.g. Length 200mm) |

## Expected outcome

- Specifications are complete and show value with unit

## Cleanup

- None (read-only scenario).

## Open questions

- The product page writes value and unit together ('200mm', '2years') while the comparison page writes '200 mm'. Which format is intended?
