import { test, expect, anonymous } from '../fixtures';
import { routes, categoryMenu, handTools, menuLabels, viewports } from '@test-support/toolshop/data/navigation';
import { messages } from '@test-support/toolshop/data/messages';

test.describe('Navigation', { tag: '@regression' }, () => {
  // These tests start in a clean browser, without the saved session.
  test.use(anonymous);

  test(
    'the header links open the home, contact and sign-in pages',
    { tag: '@smoke' },
    async ({ page, productListPage, contactPage }) => {
      await productListPage.open();
      await productListPage.header.contactLink.click();
      await expect(page).toHaveURL(routes.contact);
      await expect(contactPage.heading).toBeVisible();
      await productListPage.header.signInLink.click();
      await expect(page).toHaveURL(routes.login);
      await productListPage.header.logo.click();
      await expect(page).toHaveURL(routes.home);
      await productListPage.header.contactLink.click();
      await productListPage.header.homeLink.click();
      await expect(page).toHaveURL(routes.home);
    },
  );

  test('the categories menu lists every category and opens the category page', async ({
    page,
    productListPage,
    categoryPage,
  }) => {
    await productListPage.open();
    await productListPage.header.categoriesMenu.click();
    await expect(productListPage.header.categoryLinks).toHaveText(categoryMenu);
    await productListPage.header.categoryLink(handTools.slug).click();
    await expect(page).toHaveURL(routes.category(handTools.slug));
    await expect(categoryPage.title).toHaveText(messages.navigation.categoryTitle(handTools.label));
    await expect(categoryPage.productNames.first()).toBeVisible();
  });

  test('the chosen language translates the header and survives a reload', async ({ page, productListPage }) => {
    await productListPage.open();
    await productListPage.header.selectLanguage('de');
    await expect(productListPage.header.contactLink).toHaveText(menuLabels.de.contact);
    await expect(productListPage.header.categoriesMenu).toHaveText(menuLabels.de.categories);
    await expect(productListPage.header.signInLink).toHaveText(menuLabels.de.signIn);
    await page.reload();
    await expect(productListPage.header.languageSelect).toHaveText(menuLabels.de.language);
    await expect(productListPage.header.homeLink).toHaveText(menuLabels.de.home);
  });

  test('on a small screen the menu opens from the menu button', async ({ page, productListPage }) => {
    await page.setViewportSize(viewports.mobile);
    await productListPage.open();
    await expect(productListPage.header.contactLink).toBeHidden();
    await productListPage.header.menuToggle.click();
    await expect(productListPage.header.contactLink).toBeVisible();
  });

  test('the chat assistant opens with its quick actions and closes', async ({ productListPage }) => {
    await productListPage.open();
    await productListPage.chat.open();
    await expect(productListPage.chat.window).toBeVisible();
    await expect(productListPage.chat.quickActions).toHaveText(messages.chat.actions);
    await productListPage.chat.close();
    await expect(productListPage.chat.window).toBeHidden();
  });
});
