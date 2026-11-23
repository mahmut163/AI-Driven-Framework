"""Test templates for ShopDemo (the local demo shop).

The templates are also a reference for what a good test looks like:
  - Expected values are computed from test data, never copied from the UI.
  - Each test verifies one thing; preconditions (a filled cart) are prepared without clicking through the UI.
  - The critical path (login, add to cart, order) goes through the UI end to end and is tagged @smoke.
"""
from qa_agents.agents.generator.spec_builder import Template, TargetTemplates

TEMPLATES = TargetTemplates(
    templates=(
        Template(("valid",), "valid user logs in and is redirected to the product list", """\
await loginPage.open();
await loginPage.loginAs(users.standard);
await expect(page).toHaveURL(/\\/products\\//);""", smoke=True),
        Template(("wrong", "incorrect"), "an error message appears for a wrong password", """\
await loginPage.open();
await loginPage.login(users.standard.email, invalidPassword);
await expect(loginPage.errorMessage).toHaveText(messages.login.invalidCredentials);"""),
        Template(("empty",), "login is blocked when the fields are empty", """\
await loginPage.open();
await loginPage.login('', '');
await expect(loginPage.errorMessage).toHaveText(messages.login.requiredFields);"""),
        Template(("lock",), "the account is locked after repeated failed attempts", """\
await loginPage.open();
for (let attempt = 0; attempt < rules.maxLoginAttempts; attempt++) {
  await loginPage.login(users.standard.email, invalidPassword);
}
await expect(loginPage.lockWarning).toBeVisible();"""),
        Template(("coupon",), "INDIRIM10 coupon takes 10 percent off the subtotal", """\
const quantity = 2;
const coupon = coupons.welcome10;
const subtotal = products.headphones.price * quantity;
const discount = percentOf(subtotal, coupon.rate);
await seedCart(page, [{ product: products.headphones, quantity }]);
await cartPage.open();
await cartPage.applyCoupon(coupon.code);
await expect(cartPage.subtotal).toHaveText(formatPrice(subtotal));
await expect(cartPage.discount).toHaveText(formatPrice(discount));
await expect(cartPage.total).toHaveText(formatPrice(subtotal - discount));""", needs_session=True),
        Template(("order number",), "order number and total appear after checkout", """\
await productListPage.openProduct(products.smartwatch.name);
await productDetailPage.addToCart(1);
await productDetailPage.header.openCart();
await cartPage.proceedToCheckout();
await checkoutPage.placeOrder(buildCheckoutDetails());
await expect(orderPage.orderNumber).toHaveText(rules.orderNumberPattern);
await expect(orderPage.orderTotal).toHaveText(formatPrice(products.smartwatch.price));""",
                 needs_session=True, smoke=True),
        Template(("quantity",), "subtotal updates when the quantity changes in the cart", """\
const quantity = 3;
await seedCart(page, [{ product: products.headphones, quantity: 1 }]);
await cartPage.open();
await cartPage.setQuantity(0, quantity);
await expect(cartPage.subtotal).toHaveText(formatPrice(products.headphones.price * quantity));""",
                 needs_session=True),
        Template(("added to the cart",), "product is added to the cart and the cart counter updates", """\
await productListPage.openProduct(products.headphones.name);
await productDetailPage.addToCart(1);
await expect(productDetailPage.addedToast).toBeVisible();
await expect(productDetailPage.header.cartCount).toHaveText('1');""", needs_session=True, smoke=True),
        Template(("with their prices",), "products are listed with their prices", """\
await expect(productListPage.productCards).toHaveCount(Object.keys(products).length);
for (const product of Object.values(products)) {
  await expect(productListPage.card(product.name)).toContainText(formatPrice(product.price));
}""", needs_session=True),
    ),
    fixtures=("page", "loginPage", "productListPage", "productDetailPage", "cartPage", "checkoutPage", "orderPage"),
    imports={
        "test": "../fixtures", "expect": "../fixtures", "anonymous": "../fixtures",
        "users": "@test-support/shopdemo/data/users", "invalidPassword": "@test-support/shopdemo/data/users",
        "products": "@test-support/shopdemo/data/catalog", "coupons": "@test-support/shopdemo/data/catalog",
        "buildCheckoutDetails": "@test-support/shopdemo/data/checkout",
        "rules": "@test-support/shopdemo/data/rules",
        "messages": "@test-support/shopdemo/data/messages",
        "formatPrice": "@test-support/shopdemo/support/money", "percentOf": "@test-support/shopdemo/support/money",
        "seedCart": "../support/cart-state",
    },
    session_start_steps="await productListPage.open();",
    login_steps="await loginPage.open();\nawait loginPage.loginAs(users.standard);",
    login_suite="Login",
    flow_suite="Purchase",
)
